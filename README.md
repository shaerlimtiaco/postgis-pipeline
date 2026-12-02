# PostGIS Spatial Database & Automated Earthquake Pipeline

[![Earthquake pipeline](https://github.com/shaerlimtiaco/postgis-pipeline/actions/workflows/pipeline.yml/badge.svg)](https://github.com/shaerlimtiaco/postgis-pipeline/actions/workflows/pipeline.yml)

A spatial database for the Seattle–Tacoma region, built with **PostgreSQL + PostGIS** and loaded with Python, plus an **automated ETL pipeline** that pulls live USGS earthquake data into the database every day with **GitHub Actions**.

## What this project does

1. **Loads three datasets into PostGIS** from my earlier projects: 14 city boundaries, 5,617 FEMA flood hazard polygons, and 817,524 Microsoft building footprints, each with a spatial (GiST) index.
2. **Answers spatial questions in SQL**, including how many buildings in each city sit in a FEMA flood zone.
3. **Runs a daily ETL pipeline** (`pipeline.py`): extracts the USGS 30-day earthquake feed, transforms it (filters to Washington, converts time to UTC, separates depth, reprojects), and loads it into PostGIS.
4. **Publishes the results automatically.** Each morning GitHub Actions starts a temporary PostGIS database, runs the pipeline, and commits a fresh [`washington_earthquakes.geojson`](washington_earthquakes.geojson), which GitHub displays as a map.

## Key results

### Buildings in FEMA flood zones (King County cities)

| City | 100-year | 500-year | Levee-protected | Total |
|---|---|---|---|---|
| Renton | 119 | 1,301 | 1 | 1,421 |
| Kent | 502 | 36 | 762 | 1,300 |
| Seattle | 431 | 417 | 0 | 848 |
| Auburn | 396 | 110 | 0 | 506 |
| Burien | 67 | 0 | 0 | 67 |
| Des Moines | 55 | 3 | 0 | 58 |
| Federal Way | 27 | 0 | 0 | 27 |
| Tukwila | 22 | 0 | 0 | 22 |

- **Validation:** the SQL results match my earlier Python (GeoPandas) analysis exactly, including 118,009 buildings across the five cities in my [flood risk project](https://github.com/shaerlimtiaco/south-king-flood-risk), and city areas match my [Puget Sound cities project](https://github.com/shaerlimtiaco/puget-sound-cities).
- **Limitation:** the FEMA data covers King County only, so Pierce County cities (Tacoma, Lakewood, Puyallup, Fife, Milton) show no results. That means missing data, not zero risk.

### Earthquakes near the region (30 days ending December 2, 2026)

- About 170 earthquakes in Washington per 30-day window.
- A **magnitude 3.41 earthquake at Lea Hill in Auburn (November 20, 2026)** was within 10 miles of 12 of the 14 cities, found with `ST_DWithin`.

## Example spatial SQL

```sql
-- Earthquakes within 10 miles of each city (data in EPSG:2927, feet)
SELECT c.name, COUNT(e.quake_id) AS quakes, MAX(e.mag) AS strongest
FROM cities c
LEFT JOIN earthquakes e
  ON ST_DWithin(c.geometry, e.geometry, 52800)
GROUP BY c.name
ORDER BY quakes DESC;
```

## Tools

PostgreSQL 19 · PostGIS 3.7 · Python (GeoPandas, SQLAlchemy, psycopg) · SQL · GitHub Actions · Git

## Files

| File | Purpose |
|---|---|
| `load_data.ipynb` | Loads data into PostGIS and runs the spatial SQL analysis |
| `pipeline.py` | The ETL pipeline (extract, transform, load) |
| `.github/workflows/pipeline.yml` | Runs the pipeline daily on GitHub Actions |
| `washington_earthquakes.geojson` | Latest Washington earthquakes, updated daily |
| `flood_buildings_by_city.csv` | Buildings in flood zones by city |
| `requirements.txt` | Python libraries the pipeline needs |

## Run it yourself

```
pip install -r requirements.txt
set PGPASSWORD=your_password
python pipeline.py
```

Requires a local PostgreSQL database named `gisdb` with PostGIS enabled. The password is read from an environment variable or asked for at run time, and is never stored in the code.

**Data sources:** [USGS Earthquake Hazards Program](https://earthquake.usgs.gov/earthquakes/feed/), [FEMA National Flood Hazard Layer](https://msc.fema.gov/), [Microsoft US Building Footprints](https://github.com/microsoft/USBuildingFootprints).