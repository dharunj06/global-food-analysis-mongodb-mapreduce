import os
import sys
import traceback
from pymongo import MongoClient, errors


# Use environment variable for MongoDB URI; fallback keeps previous behavior for now
MONGODB_URI = os.getenv(
    "MONGODB_URI",
    "mongodb+srv://adminuser:Admin123@cluster0.osbzggl.mongodb.net/?retryWrites=true&w=majority&appName=Cluster0",
)


def main(limit=10):
    try:
        client = MongoClient(MONGODB_URI, serverSelectionTimeoutMS=5000)
        client.admin.command("ping")
    except Exception:
        print("Error: could not connect to MongoDB with the provided URI.")
        traceback.print_exc()
        sys.exit(1)

    db = client.get_database("fooddata")
    collection = db.get_collection("foodproducts")

    # Aggregation pipeline to group by trimmed main_category
    pipeline = [
        {"$match": {"main_category": {"$exists": True, "$ne": "", "$type": "string"}}},
        {"$project": {"category": {"$trim": {"input": "$main_category"}}}},
        {"$group": {"_id": "$category", "count": {"$sum": 1}}},
        {"$sort": {"count": -1}},
        {"$limit": limit},
    ]

    try:
        results = list(collection.aggregate(pipeline))
    except errors.PyMongoError:
        print("MongoDB error during aggregation:")
        traceback.print_exc()
        sys.exit(1)

    print("\n🍴 Top {} Food Categories:".format(limit))
    if not results:
        print("(no results returned)")
        try:
            total = collection.count_documents({})
            sample = collection.find_one()
            print(f"Collection total documents: {total}")
            print("Sample document (truncated):")
            if sample:
                for k, v in list(sample.items())[:10]:
                    print(f"  {k}: {str(v)[:200]}")
            else:
                print("  (collection is empty)")
        except Exception:
            traceback.print_exc()
        return

    for doc in results:
        key = doc.get("_id")
        if key is None or (isinstance(key, str) and key.strip() == ""):
            key = "(empty)"
        print(f"{key}: {int(doc.get('count', 0))}")


if __name__ == "__main__":
    try:
        lim = int(sys.argv[1]) if len(sys.argv) > 1 else 10
    except ValueError:
        lim = 10
    main(limit=lim)
