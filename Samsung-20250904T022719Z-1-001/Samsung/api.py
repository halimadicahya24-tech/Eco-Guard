# app_fixed.py
from flask import Flask, request, jsonify
from datetime import datetime

from pymongo.mongo_client import MongoClient
from pymongo.server_api import ServerApi

# ganti uri dengan milikmu (jangan commit ke repo publik)
uri = "mongodb+srv://halimadicahya24_db_user:wkekdine@cluster0.wvwiltq.mongodb.net/?retryWrites=true&w=majority&appName=Cluster0"

# Connect ke Mongo (cek koneksi segera)
try:
    client = MongoClient(uri, server_api=ServerApi('1'), serverSelectionTimeoutMS=5000)
    client.admin.command('ping')
    print("Pinged your deployment. You successfully connected to MongoDB!")
except Exception as e:
    raise RuntimeError(f"Could not connect to MongoDB: {e}")

DB_NAME = "water_monitor"
COLLECTION = "readings"

db = client[DB_NAME]
col = db[COLLECTION]

# index (opsional)
col.create_index("device")
col.create_index("received_at")

app = Flask(__name__)

# fields yang wajib sesuai payload dari ESP32
REQUIRED = ["ph", "tds", "turbidity"]

def validate_payload(data):
    if not isinstance(data, dict):
        return False, "Payload harus berupa JSON object"
    for f in REQUIRED:
        if f not in data:
            return False, f"Field '{f}' required"
    try:
        ph = float(data["ph"])
        tds = float(data["tds"])
        turb = float(data["turbidity"])
    except (TypeError, ValueError):
        return False, "Fields must be numeric"
    if not (0.0 <= ph <= 14.0) or tds < 0 or turb < 0:
        return False, "Range error"
    device = data.get("device", "esp32-unknown")
    device_ts = data.get("timestamp")
    doc = {
        "device": str(device),
        "ph": ph,
        "tds": tds,
        "turbidity": turb,
        "device_timestamp": device_ts,
        "received_at": datetime.utcnow()
    }
    return True, doc

@app.route("/read_sensor", methods=["POST"])
def add_reading():
    if not request.is_json:
        return jsonify({"ok": False, "error": "Request harus JSON"}), 400

    payload = request.get_json()
    ok, doc_or_err = validate_payload(payload)
    if not ok:
        return jsonify({"ok": False, "error": doc_or_err}), 400  # perbaikan: pakai doc_or_err

    try:
        res = col.insert_one(doc_or_err)
    except Exception as e:
        return jsonify({"ok": False, "error": f"Gagal simpan ke DB: {e}"}), 500

    return jsonify({"ok": True, "inserted_id": str(res.inserted_id)}), 201

@app.route("/access_sensor_last", methods=["GET"])
def latest():
    try:
        limit = int(request.args.get("limit", 10))
    except (ValueError, TypeError):
        limit = 10
    if limit < 1:
        limit = 1
    if limit > 100:
        limit = 100

    cursor = col.find({}).sort("_id", -1).limit(limit)
    out = []
    for d in cursor:
        d["_id"] = str(d["_id"])
        out.append(d)
    return jsonify({"ok": True, "count": len(out), "data": out}), 200

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
