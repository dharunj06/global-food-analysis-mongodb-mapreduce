from pymongo import MongoClient

# Connect to MongoDB Atlas
client = MongoClient("mongodb+srv://adminuser:Admin123@cluster0.osbzggl.mongodb.net/?retryWrites=true&w=majority&appName=Cluster0")

db = client["fooddata"]
collection = db["foodproducts"]

print("✅ Connected to MongoDB Atlas")
print("📦 Total records before cleaning:", collection.count_documents({}))

# Step 1: Remove documents without product_name or category
collection.delete_many({"product_name": {"$in": [None, ""]}})
collection.delete_many({"categories": {"$in": [None, ""]}})

# Step 2: Remove duplicates based on product_name
pipeline = [
    {"$group": {"_id": "$product_name", "dups": {"$addToSet": "$_id"}, "count": {"$sum": 1}}},
    {"$match": {"count": {"$gt": 1}}}
]
for doc in collection.aggregate(pipeline):
    del doc["dups"][0]  # keep one
    collection.delete_many({"_id": {"$in": doc["dups"]}})

# Step 3: Standardize brand and category names (lowercase for consistency)
collection.update_many({}, [{"$set": {"brands": {"$toLower": "$brands"}}}])
collection.update_many({}, [{"$set": {"categories": {"$toLower": "$categories"}}}])

print("✅ Cleaning complete.")
print("📊 Total records after cleaning:", collection.count_documents({}))
