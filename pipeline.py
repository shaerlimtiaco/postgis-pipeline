"""USGS earthquake ETL pipeline: extract the live feed, keep Washington, load into PostGIS."""
import os
import getpass
from datetime import datetime

import geopandas as gpd
import pandas as pd
from sqlalchemy import create_engine

URL = "https://earthquake.usgs.gov/earthquakes/feed/v1.0/summary/all_month.geojson"
WEST, SOUTH, EAST, NORTH = -124.8, 45.5, -116.9, 49.0  # Washington State box


def extract(url):
    """Download the last 30 days of earthquakes worldwide."""
    quakes = gpd.read_file(url)
    print(f"Extract: {len(quakes)} earthquakes worldwide")
    return quakes


def transform(quakes):
    """Keep Washington, clean the columns, convert time and CRS."""
    wa = quakes.cx[WEST:EAST, SOUTH:NORTH].copy()
    wa["quake_id"] = wa["net"] + wa["code"]
    wa["time"] = pd.to_datetime(wa["time"], unit="ms", utc=True)
    wa["depth_km"] = wa.geometry.z
    wa = wa[["quake_id", "mag", "place", "time", "depth_km", "geometry"]]
    wa = wa.set_geometry(wa.geometry.force_2d()).to_crs(2927)
    print(f"Transform: {len(wa)} earthquakes in Washington")
    return wa


def load(wa, engine):
    """Write the earthquakes to PostGIS, replacing the old table."""
    wa.to_postgis("earthquakes", engine, if_exists="replace")
    print(f"Load: {len(wa)} rows written to the earthquakes table")


if __name__ == "__main__":
    password = os.environ.get("PGPASSWORD") or getpass.getpass("PostgreSQL password: ")
    engine = create_engine(f"postgresql://postgres:{password}@localhost:5432/gisdb")
    wa = transform(extract(URL))
    load(wa, engine)
    wa.to_crs(4326).to_file("washington_earthquakes.geojson", driver="GeoJSON")
    print(f"Pipeline finished at {datetime.now():%Y-%m-%d %H:%M}")