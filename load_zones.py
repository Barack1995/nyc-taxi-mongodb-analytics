"""Load NYC taxi zone boundaries into MongoDB."""
import os
import geopandas as gpd
from pymongo import MongoClient
from shapely.geometry import mapping

client = MongoClient(os.environ.get("MONGODB_URI", "mongodb://localhost:27017"))
db = client.nyc_taxi
zones_collection = db.zones

zones = gpd.read_file("taxi_zones/taxi_zones/taxi_zones.shp").to_crs(epsg=4326)

zones_collection.drop()
documents = []
for _, row in zones.iterrows():
    documents.append({
        "_id": int(row["LocationID"]),
        "zone": row["zone"],
        "borough": row["borough"],
        "area": mapping(row["geometry"]),
    })
zones_collection.insert_many(documents)
zones_collection.create_index([("area", "2dsphere")])
print(f"Loaded {zones_collection.count_documents({})} zones.")
