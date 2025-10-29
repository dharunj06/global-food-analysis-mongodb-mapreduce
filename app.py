from flask import Flask, render_template, request, jsonify
from pymongo import MongoClient
import os
import traceback


app = Flask(__name__)

# MongoDB connection (use environment variable when possible)
MONGODB_URI = os.getenv(
    "MONGODB_URI",
    "mongodb+srv://adminuser:Admin123@cluster0.osbzggl.mongodb.net/?retryWrites=true&w=majority&appName=Cluster0",
)

collection = None
try:
    client = MongoClient(MONGODB_URI, serverSelectionTimeoutMS=5000)
    # quick ping to validate connection; if it fails we'll still start the server
    client.admin.command("ping")
    db = client["fooddata"]
    collection = db["foodproducts"]
    print("MongoDB: connected to database 'fooddata' and collection 'foodproducts'")
except Exception:
    print("Warning: could not connect to MongoDB with the provided URI. The server will still start but analysis endpoints will return an error.")
    traceback.print_exc()

# ------------------------------
#  Aggregation pipelines
# ------------------------------

def top_brands():
    pipeline = [
        {"$match": {"brands": {"$exists": True, "$ne": ""}}},
        {"$group": {"_id": {"$trim": {"input": "$brands"}}, "count": {"$sum": 1}}},
        {"$sort": {"count": -1}},
        {"$limit": 10}
    ]
    if collection is None:
        raise RuntimeError("No MongoDB collection available")
    results = list(collection.aggregate(pipeline))
    return [{"name": doc["_id"], "count": doc["count"]} for doc in results]


def top_categories():
    pipeline = [
        {"$match": {"categories": {"$exists": True, "$ne": ""}}},
        {"$group": {"_id": {"$trim": {"input": "$categories"}}, "count": {"$sum": 1}}},
        {"$sort": {"count": -1}},
        {"$limit": 10}
    ]
    if collection is None:
        raise RuntimeError("No MongoDB collection available")
    results = list(collection.aggregate(pipeline))
    return [{"name": doc["_id"], "count": doc["count"]} for doc in results]


def top_countries():
    # Use the countries_en field which holds the English country name (matches
    # mapreduce_top_countries.py). Trim values, group and count the top 10.
    pipeline = [
        {"$match": {"countries_en": {"$exists": True, "$ne": "", "$type": "string"}}},
        {"$project": {"country": {"$trim": {"input": "$countries_en"}}}},
        {"$group": {"_id": "$country", "count": {"$sum": 1}}},
        {"$sort": {"count": -1}},
        {"$limit": 10}
    ]
    if collection is None:
        raise RuntimeError("No MongoDB collection available")
    results = list(collection.aggregate(pipeline))
    out = []
    for doc in results:
        name = doc.get("_id")
        if name is None or (isinstance(name, str) and name.strip() == ""):
            name = "(empty)"
        out.append({"name": name, "count": doc.get("count", 0)})
    return out


# ------------------------------
#  Routes
# ------------------------------

@app.route('/')
def home():
    return render_template('index.html')


@app.route('/run_analysis', methods=['POST'])
def run_analysis():
    data = request.get_json()
    analysis_type = data.get('type')

    if analysis_type == 'brands':
        try:
            result = top_brands()
        except Exception as e:
            return jsonify({"error": str(e)}), 500
    elif analysis_type == 'categories':
        try:
            result = top_categories()
        except Exception as e:
            return jsonify({"error": str(e)}), 500
    elif analysis_type == 'countries':
        try:
            result = top_countries()
        except Exception as e:
            return jsonify({"error": str(e)}), 500
    else:
        return jsonify({"error": "Invalid analysis type"}), 400

    return jsonify(result)


if __name__ == '__main__':
    # Explicit host/port so running "python app.py" always listens on 127.0.0.1:5000
    host = os.getenv('FLASK_RUN_HOST', '127.0.0.1')
    port = int(os.getenv('FLASK_RUN_PORT', '5000'))
    print(f"Starting Flask app on http://{host}:{port}/")
    try:
        app.run(host=host, port=port, debug=True)
    except Exception:
        print("Error running Flask app:")
        traceback.print_exc()
