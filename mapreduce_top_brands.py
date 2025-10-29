from pymongo import MongoClient

# Connect to MongoDB Atlas
client = MongoClient("mongodb+srv://adminuser:Admin123@cluster0.osbzggl.mongodb.net/?retryWrites=true&w=majority&appName=Cluster0")
db = client["fooddata"]
collection = db["foodproducts"]

# Aggregation pipeline to compute top brands
pipeline = [
    {"$match": {"brands": {"$exists": True, "$ne": ""}}},
    {"$group": {"_id": {"$trim": {"input": "$brands"}}, "count": {"$sum": 1}}},
    {"$sort": {"count": -1}},
    {"$limit": 10}
]

results = list(collection.aggregate(pipeline))

print("\nTop 10 Brands:")
for doc in results:
    print(f"{doc['_id']}: {doc['count']}")
