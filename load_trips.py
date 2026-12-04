"""Load NYC Yellow Taxi trip data into MongoDB, in batches."""
import os
import sys
import pandas as pd
from pymongo import MongoClient

client = MongoClient(os.environ.get("MONGODB_URI", "mongodb://localhost:27017"))
db = client.nyc_taxi
trips = db.trips

filename = sys.argv[1] if len(sys.argv) > 1 else "yellow_tripdata_2024-01.parquet"
df = pd.read_parquet(filename)

trips.drop()

batch_size = 50000
total = len(df)
for start in range(0, total, batch_size):
    batch = df.iloc[start:start + batch_size].to_dict("records")
    trips.insert_many(batch)
    print(f"Inserted {min(start + batch_size, total):,} / {total:,}")

print(f"Done. {trips.count_documents({}):,} trips in the collection.")
