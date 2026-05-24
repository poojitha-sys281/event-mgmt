from flask import Flask, render_template, request, redirect, url_for
from pymongo import MongoClient
from bson import ObjectId
from datetime import datetime
import os

app = Flask(__name__)

MONGO_URI = os.environ.get("MONGO_URI", "mongodb://localhost:27017/")
client = MongoClient(MONGO_URI, serverSelectionTimeoutMS=5000)
db = client["event_management_db"]
events = db["events"]
registrations = db["registrations"]


# ── READ – List all events ─────────────────────────────────
@app.route("/")
def index():
    all_events = list(events.find().sort("date", 1))
    # attach attendee count to each event
    for e in all_events:
        e["attendee_count"] = registrations.count_documents({"event_id": e["_id"]})
    return render_template("index.html", events=all_events)


# ── CREATE event – Show form ───────────────────────────────
@app.route("/add", methods=["GET"])
def add_event_form():
    return render_template("add.html")


# ── CREATE event – Handle submit ───────────────────────────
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


# ── UPDATE event – Show form ───────────────────────────────
@app.route("/edit/<id>", methods=["GET"])
def edit_event_form(id):
    event = events.find_one({"_id": ObjectId(id)})
    return render_template("edit.html", event=event)


# ── UPDATE event – Handle submit ───────────────────────────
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


# ── DELETE event ───────────────────────────────────────────
@app.route("/delete/<id>")
def delete_event(id):
    events.delete_one({"_id": ObjectId(id)})
    registrations.delete_many({"event_id": ObjectId(id)})  # cascade delete
    return redirect(url_for("index"))


# ── REGISTER – Show form ───────────────────────────────────
@app.route("/register/<event_id>", methods=["GET"])
def register_form(event_id):
    event = events.find_one({"_id": ObjectId(event_id)})
    return render_template("register.html", event=event)


# ── REGISTER – Handle submit ───────────────────────────────
@app.route("/register/<event_id>", methods=["POST"])
def register(event_id):
    event = events.find_one({"_id": ObjectId(event_id)})
    current_count = registrations.count_documents({"event_id": ObjectId(event_id)})

    if current_count >= event["capacity"]:
        status = "waitlisted"
    else:
        status = "confirmed"

    registration = {
        "event_id":    ObjectId(event_id),
        "name":        request.form["name"],
        "email":       request.form["email"],
        "phone":       request.form["phone"],
        "college":     request.form["college"],
        "status":      status,
        "registered_at": datetime.utcnow()
    }
    registrations.insert_one(registration)
    return redirect(url_for("attendees", event_id=event_id))


# ── ATTENDEES – List all for an event ─────────────────────
@app.route("/attendees/<event_id>")
def attendees(event_id):
    event = events.find_one({"_id": ObjectId(event_id)})
    all_attendees = list(registrations.find({"event_id": ObjectId(event_id)}).sort("registered_at", 1))
    confirmed = [a for a in all_attendees if a["status"] == "confirmed"]
    waitlisted = [a for a in all_attendees if a["status"] == "waitlisted"]
    return render_template("attendees.html", event=event, confirmed=confirmed, waitlisted=waitlisted)


# ── REMOVE ATTENDEE ────────────────────────────────────────
@app.route("/remove/<event_id>/<reg_id>")
def remove_attendee(event_id, reg_id):
    registrations.delete_one({"_id": ObjectId(reg_id)})
    return redirect(url_for("attendees", event_id=event_id))


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port, debug=False)