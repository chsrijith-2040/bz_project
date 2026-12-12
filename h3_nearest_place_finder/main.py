import time
import streamlit as st
import pandas as pd
from data_loader import load_places_from_csv
from build_h3_index import build_h3_index
from h3_search import h3_search
from brute_force import brute_force_search

st.set_page_config(page_title="H3 Nearest Place Finder", page_icon="📍")
st.title("📍 H3 Nearest Place Finder")
st.write("Find the K nearest places by category using H3 hexagonal indexing.")

@st.cache_data
def get_places():
    return load_places_from_csv("sample_data.csv")

places = get_places()
if not places:
    st.error("No valid places loaded from sample_data.csv.")
    st.stop()

resolution = st.sidebar.slider("H3 resolution", 5, 12, 9)
lat = st.number_input("Your latitude", -90.0, 90.0, 17.3850, format="%.6f")
lng = st.number_input("Your longitude", -180.0, 180.0, 78.4867, format="%.6f")
categories = sorted({p["category"] for p in places})
category = st.selectbox("Choose category", categories)
k = st.number_input("Number of nearest places (K)", 1, 100, 5)

if st.button("Search nearest places", type="primary"):
    t0 = time.perf_counter()
    index = build_h3_index(places, resolution)
    build_ms = (time.perf_counter() - t0) * 1000

    t0 = time.perf_counter()
    h3_results = h3_search(index, lat, lng, category, int(k), resolution)
    h3_ms = (time.perf_counter() - t0) * 1000

    t0 = time.perf_counter()
    brute_results = brute_force_search(places, lat, lng, category, int(k))
    brute_ms = (time.perf_counter() - t0) * 1000

    st.subheader(f"Nearest {category.title()} results")
    if h3_results:
        rows = []
        for rank, item in enumerate(h3_results, 1):
            p = item["place"]
            rows.append({
                "Rank": rank, "Name": p["name"], "Category": p["category"].title(),
                "Distance (km)": round(item["distance_km"], 3),
                "Address": p.get("address", ""), "Latitude": p["lat"], "Longitude": p["lng"]
            })
        st.dataframe(pd.DataFrame(rows), use_container_width=True, hide_index=True)
    else:
        st.info(f"No places found for category: {category}")

    st.subheader("Performance comparison")
    st.dataframe(pd.DataFrame([
        {"Method": "H3 search", "Query time (ms)": round(h3_ms, 4)},
        {"Method": "Brute force", "Query time (ms)": round(brute_ms, 4)}
    ]), use_container_width=True, hide_index=True)
    st.caption(f"H3 index construction: {build_ms:.4f} ms")

    h3_ids = [str(x["place"]["id"]) for x in h3_results]
    brute_ids = [str(x["place"]["id"]) for x in brute_results]
    if h3_ids == brute_ids:
        st.success("H3 and brute-force returned the same ordered results.")
    else:
        st.error("Results differ. Check data and implementation.")

st.divider()
st.caption("The CSV contains synthetic test records, not verified live businesses.")
