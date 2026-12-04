"""NYC Taxi Trip Analysis — Streamlit dashboard."""
import streamlit as st
import pandas as pd
import aggregation_queries as queries

st.set_page_config(page_title="NYC Taxi Analytics", layout="wide")
st.title("NYC Taxi Trip Analytics")
st.caption("January 2024 Yellow Taxi data, analyzed with MongoDB aggregation pipelines.")

PAYMENT_LABELS = {0: "Unknown", 1: "Credit card", 2: "Cash", 3: "No charge", 4: "Dispute"}
RATE_LABELS = {
    1.0: "Standard", 2.0: "JFK", 3.0: "Newark",
    4.0: "Nassau/Westchester", 5.0: "Negotiated fare",
    6.0: "Group ride", 99.0: "Unknown",
}

stats = queries.overall_stats()
a, b, c, d = st.columns(4)
a.metric("Total Trips", f"{stats['total_trips']:,}")
b.metric("Total Revenue", f"${stats['total_revenue']:,.0f}")
c.metric("Avg Fare", f"${stats['avg_fare']}")
d.metric("Avg Distance", f"{stats['avg_distance']} mi")

time_tab, zones_tab, fares_tab, map_tab = st.tabs(
    ["Trends Over Time", "Zones & Routes", "Fares & Rates", "Map Search"]
)

with time_tab:
    st.subheader("Busiest hours of the day")
    hours_frame = pd.DataFrame(queries.trips_by_hour())
    st.dataframe(hours_frame, hide_index=True)
    st.write("")
    st.bar_chart(hours_frame, x="hour", y="trip_count")

    st.subheader("Trips by day of week")
    st.caption("1 = Sunday, 7 = Saturday")
    dow_frame = pd.DataFrame(queries.trips_by_day_of_week())
    st.dataframe(dow_frame, hide_index=True)
    st.write("")
    st.bar_chart(dow_frame, x="day_of_week", y="trip_count")

    st.subheader("Trips by day of month")
    dom_frame = pd.DataFrame(queries.trips_by_day_of_month())
    st.dataframe(dom_frame, hide_index=True)
    st.write("")
    st.bar_chart(dom_frame, x="day", y="trip_count")

    st.subheader("Revenue by hour")
    revenue_frame = pd.DataFrame(queries.revenue_by_hour())
    st.dataframe(revenue_frame, hide_index=True)
    st.write("")
    st.bar_chart(revenue_frame, x="hour", y="total_revenue")

    st.subheader("Passengers per trip")
    pax_frame = pd.DataFrame(queries.passenger_count_distribution())
    st.dataframe(pax_frame, hide_index=True)
    st.write("")
    st.bar_chart(pax_frame, x="passengers", y="trip_count")

with zones_tab:
    st.subheader("Top pickup zones")
    zones_frame = pd.DataFrame(queries.top_pickup_zones())
    st.dataframe(zones_frame, hide_index=True)
    st.write("")
    st.bar_chart(zones_frame, x="zone", y="trip_count")

    st.subheader("Top routes")
    routes_frame = pd.DataFrame(queries.top_routes())
    routes_frame["route"] = routes_frame["pickup"] + " -> " + routes_frame["dropoff"]
    st.dataframe(routes_frame[["route", "trip_count"]], hide_index=True)
    st.write("")
    st.bar_chart(routes_frame, x="route", y="trip_count")

with fares_tab:
    st.subheader("Fare and tip by payment type")
    fare_frame = pd.DataFrame(queries.fare_by_payment_type())
    fare_frame["payment_type"] = fare_frame["payment_type"].map(PAYMENT_LABELS).fillna("Unknown")
    st.dataframe(fare_frame, hide_index=True)
    st.write("")
    st.bar_chart(fare_frame, x="payment_type", y="avg_fare")

    st.subheader("Rate type breakdown")
    rate_frame = pd.DataFrame(queries.rate_type_breakdown())
    rate_frame["rate_code"] = rate_frame["rate_code"].map(RATE_LABELS).fillna("Missing")
    st.dataframe(rate_frame, hide_index=True)
    st.write("")
    st.bar_chart(rate_frame, x="rate_code", y="avg_fare")

with map_tab:
    st.subheader("Find zones near a point")
    a2, b2, c2 = st.columns(3)
    lon = a2.number_input("Longitude", value=-73.9855, format="%.4f")
    lat = b2.number_input("Latitude", value=40.7580, format="%.4f")
    radius = c2.number_input("Radius (meters)", value=2000, step=500)
    if st.button("Search"):
        results = queries.map_search(lon, lat, radius)
        if not results:
            st.info("No zones found in that radius.")
        else:
            results_frame = pd.DataFrame(results)
            st.dataframe(results_frame[["zone", "borough", "trip_count"]], hide_index=True)
            results_frame["marker_size"] = results_frame["trip_count"] / results_frame["trip_count"].max() * 100
            st.write("")
            st.map(results_frame, latitude="lat", longitude="lon", size="marker_size")
