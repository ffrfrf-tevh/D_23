# app.py - HDB Rent Explorer
import streamlit as st
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt

st.set_page_config(page_title="HDB Rent Explorer", layout="wide")


# load, clean and analyse
@st.cache_data
def load_data():
    median = pd.read_csv("MedianRentByTownAndFlatType.csv")
    rentout = pd.read_csv("RentingOutofFlatsfromJan2021.csv")
    stations = pd.read_csv("mrt_stations_clean.csv")

    # cleaning: "na" and "-" become missing values, same town
    median["median_rent"] = pd.to_numeric(median["median_rent"], errors="coerce")
    median["year"] = median["quarter"].str[:4].astype(int)
    rentout["year"] = rentout["rent_approval_date"].str[:4].astype(int)
    for d in (median, rentout):
        d["town"] = d["town"].str.strip().str.upper()
    median["flat_type"] = median["flat_type"].str.replace("-RM", "-ROOM")
    flats = ["3-ROOM", "4-ROOM"]

    # approximate town centres (lat, lon)
    centres = {"ANG MO KIO":(1.3691,103.8454),"BEDOK":(1.3236,103.9273),"BISHAN":(1.3508,103.8485),
    "BUKIT BATOK":(1.3490,103.7496),"BUKIT MERAH":(1.2819,103.8239),"BUKIT PANJANG":(1.3774,103.7719),
    "BUKIT TIMAH":(1.3294,103.8021),"CENTRAL":(1.2900,103.8520),"CHOA CHU KANG":(1.3840,103.7470),
    "CLEMENTI":(1.3151,103.7649),"GEYLANG":(1.3201,103.8918),"HOUGANG":(1.3612,103.8863),
    "JURONG EAST":(1.3329,103.7436),"JURONG WEST":(1.3404,103.7090),"KALLANG/WHAMPOA":(1.3114,103.8636),
    "MARINE PARADE":(1.3020,103.9072),"PASIR RIS":(1.3721,103.9474),"PUNGGOL":(1.4043,103.9021),
    "QUEENSTOWN":(1.2942,103.7861),"SEMBAWANG":(1.4491,103.8185),"SENGKANG":(1.3868,103.8914),
    "SERANGOON":(1.3554,103.8679),"TAMPINES":(1.3496,103.9568),"TENGAH":(1.3560,103.7330),
    "TOA PAYOH":(1.3343,103.8563),"WOODLANDS":(1.4382,103.7890),"YISHUN":(1.4304,103.8354)}

    # MRT/LRT stations near each town centre: how many within 1.5 km, and distance to the nearest one
    def km(lat1, lon1, lat2, lon2):
        p = np.pi / 180
        a = np.sin((lat2-lat1)*p/2)**2 + np.cos(lat1*p)*np.cos(lat2*p)*np.sin((lon2-lon1)*p/2)**2
        return 12742 * np.arcsin(np.sqrt(a))
    near = {t: int((km(la, lo, stations["latitude"], stations["longitude"]) <= 1.5).sum())
            for t, (la, lo) in centres.items()}
    nearest = {t: float(km(la, lo, stations["latitude"], stations["longitude"]).min())
               for t, (la, lo) in centres.items()}

    # rent growth 2021 -> 2026
    g = median[median["flat_type"].isin(flats) & median["year"].isin([2021, 2026])]
    g = g.groupby(["town", "year"])["median_rent"].mean().unstack().dropna()
    g["rent_growth_%"] = (g[2026] / g[2021] - 1) * 100
    g["rent_2026"] = g[2026]



    # number of rentals 2021 -> 2025
    s = rentout[rentout["flat_type"].isin(flats) & rentout["year"].isin([2021, 2025])]
    s = s.groupby(["town", "year"]).size().unstack()
    g["supply_change_%"] = (s[2025] / s[2021] - 1) * 100



    # rent and number of rentals in 2025-2026
    r = rentout[rentout["flat_type"].isin(flats) & rentout["year"].isin([2025, 2026])]
    r = r.groupby("town")["monthly_rent"].agg(median_rent="median", listings="count")
    r = r[r["listings"] >= 100]                      # skip towns with very few rentals
    r["affordability"] = (1 - r["median_rent"].rank(pct=True)) * 10
    r["supply"] = r["listings"].rank(pct=True) * 10


    towns = g[["rent_growth_%", "rent_2026", "supply_change_%"]].round(1).join(r, how="inner").reset_index()
    towns["stations"] = towns["town"].map(near)
    towns["nearest_km"] = towns["town"].map(nearest).round(2)
    towns["latitude"] = towns["town"].map(lambda t: centres[t][0])
    towns["longitude"] = towns["town"].map(lambda t: centres[t][1])
    rents = rentout[rentout["year"].isin([2025, 2026])][["flat_type", "monthly_rent"]]   # every rental, for the boxplot
    return towns, median[["quarter", "town", "flat_type", "median_rent"]].dropna(), rents

towns, trend, rents = load_data()


#sidebar
st.sidebar.title("Your settings")
budget = st.sidebar.slider("Max monthly rent ($)", 2500, 3600, 3100, step=50)
flat_type = st.sidebar.radio("Flat type for the trend chart", ["3-ROOM", "4-ROOM"])
picked = st.sidebar.multiselect("Towns to compare", sorted(towns["town"]),
                                default=["ANG MO KIO", "BEDOK", "YISHUN", "TAMPINES"])


# value score = 65% affordability score + 35% supply score
towns["value_score"] = (0.65 * towns["affordability"] + 0.35 * towns["supply"]).round(1)
ranked = towns[towns["median_rent"] <= budget].sort_values("value_score", ascending=False)


#header and rec
st.title("Where should a young renter rent in Singapore?")
st.write("Which HDB towns got more expensive the fastest, what might be behind it, "
         "and where does a young renter get the best value?")
if len(ranked) >= 3:
    st.success("Best-value towns for a 3- or 4-room flat under $" + str(budget) + ": "
               + ", ".join(ranked["town"].head(3).str.title()))
else:
    st.warning("Not many towns fit that budget. Try raising it.")

#main 4 tabs
tab1, tab2, tab3, tab4 = st.tabs(["Rent growth", "What drives rent", "Where to rent", "About the data"])


#tab-1
with tab1:
    top = towns.sort_values("rent_growth_%", ascending=False).iloc[0]
    a, b = st.columns(2)
    a.metric("Average growth 2021-2026", str(round(towns["rent_growth_%"].mean())) + "%")
    b.metric("Fastest growing town", top["town"].title(), "+" + str(round(top["rent_growth_%"])) + "%")
#plotting bar chart for rent growth by town
    with st.container(border=True):
        st.subheader("Rent growth by town (3- and 4-room)")
        st.bar_chart(towns.set_index("town")["rent_growth_%"].sort_values(ascending=False))
#plotting line chart for median rent over time
    with st.container(border=True):
        st.subheader("Median rent over time: " + flat_type)
        t = trend[(trend["flat_type"] == flat_type) & (trend["town"].isin(picked)) & (trend["quarter"] >= "2021-Q1")]
        st.line_chart(t.pivot_table(index="quarter", columns="town", values="median_rent"))


#tab-2
with tab2:
    st.write("Does flat type or MRT access explain rent? Left: rent by flat type. "
             "Right: rent against distance to the nearest MRT/LRT station.")
    left, right = st.columns(2)

    # chart 1: rent spread by flat type (what drives them)
    with left:
        types = ["2-ROOM", "3-ROOM", "4-ROOM", "5-ROOM", "EXECUTIVE"]
        fig, ax = plt.subplots(figsize=(5.5, 4))
        ax.boxplot([rents.loc[rents["flat_type"] == f, "monthly_rent"] for f in types])
        ax.set_xticklabels(types)
        ax.set_title("Monthly rent by flat type (2025-2026)")
        ax.set_ylabel("Monthly rent (SGD)")
        ax.grid(alpha=0.3)
        st.pyplot(fig)

    # chart 2: distance to nearest station vs rent (3- and 4-room only)
    with right:
        fig, ax = plt.subplots(figsize=(5.5, 4))
        ax.scatter(towns["nearest_km"], towns["median_rent"], s=towns["listings"] / 10,
                   color="#2a6f97", alpha=0.7, edgecolor="black")
        for _, row in towns[towns["town"].isin(picked)].iterrows():
            ax.annotate(row["town"].title(), (row["nearest_km"], row["median_rent"]), fontsize=7)
        ax.set_title("Distance to nearest station vs rent (3- and 4-room)")
        ax.set_xlabel("Distance to nearest MRT/LRT station (km, approx.)")
        ax.set_ylabel("Median monthly rent (SGD)")
        ax.grid(alpha=0.3)
        st.pyplot(fig)


#tab-3
with tab3:
    if "shortlist" not in st.session_state: # session state keeps the shortlist between clicks
        st.session_state["shortlist"] = []

    left, right = st.columns([2, 1])
    with left:
        st.subheader("Towns that fit your budget")
        if len(ranked) > 0:
            st.map(ranked[["latitude", "longitude"]]) #s
            st.dataframe(ranked[["town", "median_rent", "listings", "stations", "value_score"]], hide_index=True)
    with right:
        st.subheader("My shortlist")
        if len(ranked) > 0:
            choice = st.selectbox("Pick a town", ranked["town"])
            if st.button("Add to shortlist") and choice not in st.session_state["shortlist"]:
                st.session_state["shortlist"].append(choice)
            if st.button("Clear shortlist"):
                st.session_state["shortlist"] = []
        if len(st.session_state["shortlist"]) > 0:
            mine = towns[towns["town"].isin(st.session_state["shortlist"])]
            st.dataframe(mine[["town", "median_rent", "value_score"]], hide_index=True)


#tab-4
with tab4:
    st.dataframe(pd.DataFrame({
        "Dataset": ["Median Rent by Town and Flat Type", "Renting Out of Flats from Jan 2021", "LTA MRT Station Exit"],
        "Source": ["HDB via data.gov.sg", "HDB via data.gov.sg", "LTA via data.gov.sg"],
        "Access date": ["15/12/2026"] * 3,
        "Licence": ["Open Data Licence", "Open Data Licence", "Open Data Licence"]}), hide_index=True)
    st.write("Value score (0-10) = 65% affordability + 35% supply. "
             "Cheaper median rent and more rentals both score higher.")
