# HDB analysis 
#D23 (Anna and Mira) 

Project Context 
Rents are rising in many cities, including Singapore. HDB had 58698 active rental cases at 31 March 2026, and URA stated that private rents rose about 1.9% in 2025 and 1.3% in Q3 2026. For young renters starting out, rent can take up a large part of the monthly budget. 

Problem Statement
Which HDB towns and flat types have seen the fastest rental increases, what drives them and where would a young renter find the best value to stay? 

#HDB Rent Explorer — Singapore HDB Rental Trends & Young-Renter Guide

An interactive Streamlit dashboard built for the Datathon (December 2026) to explore Singapore HDB rental growth, key rent drivers (flat type and proximity to MRT/LRT stations), and best-value towns for young renters looking at 3- and 4-room flats.

#What’s Inside the Dashboard

* **Sidebar Controls**
  * **Max monthly rent ($):** Filter towns within a renter’s monthly budget.
  * **Flat type for the trend chart:** Switch between `3-ROOM` and `4-ROOM`.
  * **Towns to compare:** Highlight specific towns across trend lines and scatter annotations.
    
* **Tab 1 — Rent growth**
  * Headline metrics for average 2021–2026 rent growth and the fastest-growing town.
  * Bar chart of rent growth by town (3- and 4-room) and a quarterly median rent line chart (`2021-Q1` onward).
* **Tab 2 — What drives rent**
  * **Monthly rent spread by flat type (2025–2026):** Boxplot across `2-ROOM`, `3-ROOM`, `4-ROOM`, `5-ROOM`, and `EXECUTIVE` flats.
  * **Nearest station distance vs. median rent (2025–2026, 3- & 4-room):** Scatter plot comparing approximate distance (km) from town centres to the nearest MRT/LRT station against median monthly rent, sized by listing count.
* **Tab 3 — Where to rent**
  * Map and table of budget-friendly towns ranked by **Value Score** (`0–10` scale: **65% affordability** + **35% rental supply**), plus a session shortlist builder.
* **Tab 4 — About the data**
  
Dataset Declaration 
1. Name : Median Rent by Town and Flat Type 

Source: HDB via data.gov.sg 

Link: https://data.gov.sg/datasets/d_23000a00c52996c55106084ed0339566/view

Access Date: 15/12/2026

Licence / Terms of use :  Open Data Licence ("free forever for personal or commercial use") 

APA citation : "Housing & Development Board. (2015). Median Rent By Town And Flat Type (2026) [Dataset]. data.gov.sg. Retrieved December 17, 2026 from https://data.gov.sg/datasets/d_23000a00c52996c55106084ed0339566/view"

2. Name: Renting Out of Flats from Jan 2021 

Source: HDB via data.gov.sg 

Link: https://data.gov.sg/datasets/d_c9f57187485a850908655db0e8cfe651/view

Access Date: 15/12/2026

Licence / Terms of use :  Open Data Licence ("free forever for personal or commercial use") 

APA citation : "Housing & Development Board. (2021). Renting Out of Flats from Jan 2021 (2026) [Dataset]. data.gov.sg. Retrieved December 17, 2026 from https://data.gov.sg/datasets/d_c9f57187485a850908655db0e8cfe651/view"

3. Name: LTA MRT Station Exit (GEOJSON) 

Source: LTA via data.gov.sg 

Link: https://data.gov.sg/datasets?query=MRT+station+exist+&resultId=d_b39d3a0871985372d7e1637193335da5

Access Date:  16/12/2026

Licence / Terms of use :  Open Data Licence ("free forever for personal or commercial use") 

APA citation : "Land Transport Authority. (2019). LTA MRT Station Exit (GEOJSON) (2026) [Dataset]. data.gov.sg. Retrieved December 17, 2026 from https://data.gov.sg/datasets/d_b39d3a0871985372d7e1637193335da5/view"


How to run the code and dashboard 
Make sure `app.py` and the three required CSV files are in the same folder/directory:
* `MedianRentByTownAndFlatType.csv`
* `RentingOutofFlatsfromJan2021.csv`
* `mrt_stations_clean.csv`

Upload the three CSV files to the Colab Files panel and run the %%writefile app.py cell.

Install Streamlit:
Bash
!pip install -q streamlit seaborn

Ammend in the first cell : 
"Streamlit", "run", "app.py" 





