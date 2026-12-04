"""Aggregation queries for NYC Taxi trip data."""
import os
from pymongo import MongoClient

client = MongoClient(os.environ.get("MONGODB_URI", "mongodb://localhost:27017"))
db = client.nyc_taxi
trips = db.trips


def trips_by_hour():
    pipeline = [
        {"$group": {
            "_id": {"$hour": "$tpep_pickup_datetime"},
            "trip_count": {"$sum": 1},
        }},
        {"$sort": {"_id": 1}},
        {"$project": {"_id": 0, "hour": "$_id", "trip_count": 1}},
    ]
    return list(trips.aggregate(pipeline))


if __name__ == "__main__":
    for row in trips_by_hour():
        print(row)


def top_pickup_zones(limit=10):
    pipeline = [
        {"$group": {"_id": "$PULocationID", "trip_count": {"$sum": 1}}},
        {"$sort": {"trip_count": -1}},
        {"$limit": limit},
        {"$lookup": {
            "from": "zones",
            "localField": "_id",
            "foreignField": "_id",
            "as": "zone_info",
        }},
        {"$unwind": "$zone_info"},
        {"$project": {
            "_id": 0,
            "zone": "$zone_info.zone",
            "borough": "$zone_info.borough",
            "trip_count": 1,
        }},
    ]
    return list(trips.aggregate(pipeline))


def fare_by_payment_type():
    pipeline = [
        {"$group": {
            "_id": "$payment_type",
            "trip_count": {"$sum": 1},
            "avg_fare": {"$avg": "$fare_amount"},
            "avg_tip": {"$avg": "$tip_amount"},
        }},
        {"$sort": {"trip_count": -1}},
        {"$project": {
            "_id": 0,
            "payment_type": "$_id",
            "trip_count": 1,
            "avg_fare": {"$round": ["$avg_fare", 2]},
            "avg_tip": {"$round": ["$avg_tip", 2]},
        }},
    ]
    return list(trips.aggregate(pipeline))


def distance_and_duration_by_hour():
    pipeline = [
        {"$match": {"trip_distance": {"$gt": 0}}},
        {"$project": {
            "hour": {"$hour": "$tpep_pickup_datetime"},
            "trip_distance": 1,
            "duration_minutes": {"$divide": [
                {"$subtract": ["$tpep_dropoff_datetime", "$tpep_pickup_datetime"]},
                60000,
            ]},
        }},
        {"$match": {"duration_minutes": {"$gt": 0, "$lt": 180}}},
        {"$group": {
            "_id": "$hour",
            "avg_distance": {"$avg": "$trip_distance"},
            "avg_duration": {"$avg": "$duration_minutes"},
        }},
        {"$sort": {"_id": 1}},
        {"$project": {
            "_id": 0,
            "hour": "$_id",
            "avg_distance": {"$round": ["$avg_distance", 2]},
            "avg_duration": {"$round": ["$avg_duration", 2]},
        }},
    ]
    return list(trips.aggregate(pipeline))


def trips_by_day_of_week():
    pipeline = [
        {"$group": {
            "_id": {"$dayOfWeek": "$tpep_pickup_datetime"},
            "trip_count": {"$sum": 1},
            "avg_fare": {"$avg": "$fare_amount"},
        }},
        {"$sort": {"_id": 1}},
        {"$project": {
            "_id": 0,
            "day_of_week": "$_id",
            "trip_count": 1,
            "avg_fare": {"$round": ["$avg_fare", 2]},
        }},
    ]
    return list(trips.aggregate(pipeline))


def trips_by_day_of_month():
    pipeline = [
        {"$group": {
            "_id": {"$dayOfMonth": "$tpep_pickup_datetime"},
            "trip_count": {"$sum": 1},
        }},
        {"$sort": {"_id": 1}},
        {"$project": {"_id": 0, "day": "$_id", "trip_count": 1}},
    ]
    return list(trips.aggregate(pipeline))


def top_routes(limit=10):
    pipeline = [
        {"$group": {
            "_id": {"pickup": "$PULocationID", "dropoff": "$DOLocationID"},
            "trip_count": {"$sum": 1},
        }},
        {"$sort": {"trip_count": -1}},
        {"$limit": limit},
        {"$lookup": {
            "from": "zones", "localField": "_id.pickup",
            "foreignField": "_id", "as": "pickup_zone",
        }},
        {"$unwind": "$pickup_zone"},
        {"$lookup": {
            "from": "zones", "localField": "_id.dropoff",
            "foreignField": "_id", "as": "dropoff_zone",
        }},
        {"$unwind": "$dropoff_zone"},
        {"$project": {
            "_id": 0,
            "pickup": "$pickup_zone.zone",
            "dropoff": "$dropoff_zone.zone",
            "trip_count": 1,
        }},
    ]
    return list(trips.aggregate(pipeline))


def rate_type_breakdown():
    pipeline = [
        {"$group": {
            "_id": "$RatecodeID",
            "trip_count": {"$sum": 1},
            "avg_fare": {"$avg": "$fare_amount"},
            "avg_distance": {"$avg": "$trip_distance"},
        }},
        {"$sort": {"trip_count": -1}},
        {"$project": {
            "_id": 0,
            "rate_code": "$_id",
            "trip_count": 1,
            "avg_fare": {"$round": ["$avg_fare", 2]},
            "avg_distance": {"$round": ["$avg_distance", 2]},
        }},
    ]
    return list(trips.aggregate(pipeline))


def revenue_by_hour():
    pipeline = [
        {"$group": {
            "_id": {"$hour": "$tpep_pickup_datetime"},
            "trip_count": {"$sum": 1},
            "total_revenue": {"$sum": "$total_amount"},
        }},
        {"$sort": {"_id": 1}},
        {"$project": {
            "_id": 0,
            "hour": "$_id",
            "trip_count": 1,
            "total_revenue": {"$round": ["$total_revenue", 2]},
        }},
    ]
    return list(trips.aggregate(pipeline))


def zones_near_point(longitude, latitude, max_distance_meters=2000):
    origin = {"type": "Point", "coordinates": [longitude, latitude]}
    nearby_zones = list(db.zones.find(
        {"centroid": {"$near": {"$geometry": origin, "$maxDistance": max_distance_meters}}}
    ))
    zone_ids = [z["_id"] for z in nearby_zones]
    pipeline = [
        {"$match": {"PULocationID": {"$in": zone_ids}}},
        {"$group": {"_id": "$PULocationID", "trip_count": {"$sum": 1}}},
    ]
    trip_counts = {r["_id"]: r["trip_count"] for r in trips.aggregate(pipeline)}
    return [
        {
            "zone": z["zone"],
            "borough": z["borough"],
            "trip_count": trip_counts.get(z["_id"], 0),
        }
        for z in nearby_zones
    ]


def overall_stats():
    pipeline = [
        {"$group": {
            "_id": None,
            "total_trips": {"$sum": 1},
            "total_revenue": {"$sum": "$total_amount"},
            "avg_fare": {"$avg": "$fare_amount"},
            "avg_distance": {"$avg": "$trip_distance"},
        }},
        {"$project": {
            "_id": 0,
            "total_trips": 1,
            "total_revenue": {"$round": ["$total_revenue", 2]},
            "avg_fare": {"$round": ["$avg_fare", 2]},
            "avg_distance": {"$round": ["$avg_distance", 2]},
        }},
    ]
    return list(trips.aggregate(pipeline))[0]


def passenger_count_distribution():
    pipeline = [
        {"$match": {"passenger_count": {"$gte": 1, "$lte": 6}}},
        {"$group": {"_id": "$passenger_count", "trip_count": {"$sum": 1}}},
        {"$sort": {"_id": 1}},
        {"$project": {"_id": 0, "passengers": "$_id", "trip_count": 1}},
    ]
    return list(trips.aggregate(pipeline))


def map_search(longitude, latitude, max_distance_meters=2000):
    origin = {"type": "Point", "coordinates": [longitude, latitude]}
    nearby_zones = list(db.zones.find(
        {"centroid": {"$near": {"$geometry": origin, "$maxDistance": max_distance_meters}}}
    ))
    zone_ids = [z["_id"] for z in nearby_zones]
    pipeline = [
        {"$match": {"PULocationID": {"$in": zone_ids}}},
        {"$group": {"_id": "$PULocationID", "trip_count": {"$sum": 1}}},
    ]
    trip_counts = {r["_id"]: r["trip_count"] for r in trips.aggregate(pipeline)}
    return [
        {
            "zone": z["zone"],
            "borough": z["borough"],
            "trip_count": trip_counts.get(z["_id"], 0),
            "lon": z["centroid"]["coordinates"][0],
            "lat": z["centroid"]["coordinates"][1],
        }
        for z in nearby_zones
    ]
