from flask import Flask, render_template, request, redirect, url_for
from pymongo import MongoClient
from bson import ObjectId
from datetime import datetime
import os

app = Flask(__name__)

# ── DB CONNECTION ──────────────────────────────────────────
MONGO_URI = os.environ.get("MONGO_URI", "mongodb://localhost:27017/")
client = MongoClient(MONGO_URI, serverSelectionTimeoutMS=5000)
db = client["event_management_db"]
events = db["events"]


# ── READ – List all events ─────────────────────────────────
@app.route("/")
def index():
    all_events = list(events.find().sort("date", 1))
    return render_template("index.html", events=all_events)


# ── CREATE – Show form ─────────────────────────────────────
@app.route("/add", methods=["GET"])
def add_event_form():
    return render_template("add.html")


# ── CREATE – Handle form submit ────────────────────────────
@app.route("/add", methods=["POST"])
def add_event():
    event = {
        "title":       request.form["title"],
        "description": request.form["description"],
        "date":        request.form["date"],
        "location":    request.form["location"],
        "capacity":    int(request.form["capacity"]),
        "category":    request.form["category"],
        "status":      "upcoming",
        "created_at":  datetime.utcnow()
    }
    events.insert_one(event)
    return redirect(url_for("index"))


# ── UPDATE – Show pre-filled form ─────────────────────────
@app.route("/edit/<id>", methods=["GET"])
def edit_event_form(id):
    event = events.find_one({"_id": ObjectId(id)})
    return render_template("edit.html", event=event)


# ── UPDATE – Handle form submit ────────────────────────────
@app.route("/edit/<id>", methods=["POST"])
def edit_event(id):
    events.update_one(
        {"_id": ObjectId(id)},
        {"$set": {
            "title":       request.form["title"],
            "description": request.form["description"],
            "date":        request.form["date"],
            "location":    request.form["location"],
            "capacity":    int(request.form["capacity"]),
            "category":    request.form["category"],
            "status":      request.form["status"],
        }}
    )
    return redirect(url_for("index"))


# ── DELETE ─────────────────────────────────────────────────
@app.route("/delete/<id>")
def delete_event(id):
    events.delete_one({"_id": ObjectId(id)})
    return redirect(url_for("index"))


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port, debug=False)