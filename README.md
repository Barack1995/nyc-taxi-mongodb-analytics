# NYC Taxi Trip Analytics

A MongoDB + Streamlit project that studies one month of New York City taxi trips. Built for my Advanced Database Management Systems final project.

## What this project does

This project loads almost 3 million NYC taxi trips into MongoDB, runs summary queries on them, and shows the results on a Streamlit dashboard with tables, charts, and a map search.

## Dataset

- **Name:** NYC Yellow Taxi Trip Data
- **Source:** NYC Taxi and Limousine Commission (TLC), a government open-data source
- **Period used:** January 2024
- **File format:** Parquet
- **Trip records:** 2,964,624
- **Supporting files:** `taxi_zone_lookup.csv` (zone ID to name/borough) and a shapefile of 263 zone boundaries

## Database design

MongoDB holds two collections:

- **trips** : one document per taxi trip (2,964,624 documents), indexed on `tpep_pickup_datetime` and `PULocationID`
- **zones** :one document per NYC taxi zone (263 documents), with its boundary shape and center point, indexed as `area` (2dsphere) and `centroid` (2dsphere)

## Dashboard

The Streamlit dashboard shows four summary numbers at the top (Total Trips, Total Revenue, Avg Fare, Avg Distance) and four tabs:

- **Trends Over Time**: Busiest hours, trips by day of week, trips by day of month, revenue by hour, passengers per trip
- **Zones & Routes**: Top pickup zones, top routes
- **Fares & Rates**: Fare and tip by payment type, rate type breakdown
- **Map Search**: Search by longitude, latitude, and radius; shows nearby zones as a table and on a map

## How to run it

1. Clone the repository and open it (for example, in a GitHub Codespace).
2. Install the needed Python packages: