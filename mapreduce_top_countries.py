import os
import sys
import traceback
from pymongo import MongoClient, errors


# Configuration: prefer an environment variable for the URI
MONGODB_URI = os.getenv(
    "MONGODB_URI",
    "mongodb+srv://adminuser:Admin123@cluster0.osbzggl.mongodb.net/?retryWrites=true&w=majority&appName=Cluster0",
)


def main(limit=10):
    try:
        client = MongoClient(MONGODB_URI, serverSelectionTimeoutMS=5000)
        # quick ping to validate connection
        client.admin.command("ping")
    except Exception:
        print("Error: could not connect to MongoDB with the provided URI.")
        traceback.print_exc()
        sys.exit(1)

    db = client.get_database("fooddata")
    collection = db.get_collection("foodproducts")

    # Use an aggregation pipeline (faster than mapReduce and more reliable)
    # Match only documents where countries_en exists, is not empty, and is a string
    pipeline = [
        {"$match": {"countries_en": {"$exists": True, "$ne": "", "$type": "string"}}},
        {"$project": {"country": {"$trim": {"input": "$countries_en"}}}},
        {"$group": {"_id": "$country", "count": {"$sum": 1}}},
        {"$sort": {"count": -1}},
        {"$limit": limit},
    ]

    try:
        results = list(collection.aggregate(pipeline))
    except errors.PyMongoError:
        print("MongoDB error during aggregation:")
        traceback.print_exc()
        sys.exit(1)

    print("\n🌎 Top {} Countries by Product Count:".format(limit))
    if not results:
        print("(no results returned)")
        # show diagnostic: count docs in collection and an example doc
        try:
            total = collection.count_documents({})
            sample = collection.find_one()
            print(f"Collection total documents: {total}")
            print("Sample document (truncated):")
            if sample:
                # print only top-level keys and values for quick inspect
                for k, v in list(sample.items())[:10]:
                    print(f"  {k}: {str(v)[:200]}")
            else:
                print("  (collection is empty)")
        except Exception:
            traceback.print_exc()
        return

    for doc in results:
        # some _id values may be None or empty string — handle gracefully
        key = doc.get("_id")
        if key is None or (isinstance(key, str) and key.strip() == ""):
            key = "(empty)"
        print(f"{key}: {int(doc.get('count', 0))}")


if __name__ == "__main__":
    # optional: allow passing a limit as first CLI arg
    try:
        lim = int(sys.argv[1]) if len(sys.argv) > 1 else 10
    except ValueError:
        lim = 10
    main(limit=lim)
