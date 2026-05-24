# Event Management System
**Tech Stack:** Python · Flask · MongoDB · PyMongo · Jinja2

---

## Run Locally

```bash
# 1. Install dependencies
pip install -r requirements.txt

# 2. Make sure MongoDB is running
mongod

# 3. Start the Flask app
python app.py
```
Visit → http://localhost:5000

---

## Deploy to Render + MongoDB Atlas

### Step 1 — MongoDB Atlas (free)
1. Sign up at https://mongodb.com/atlas
2. Create a free M0 cluster
3. Create a DB user (save username + password)
4. Network Access → Allow from anywhere (0.0.0.0/0)
5. Connect → Drivers → copy connection string:
   `mongodb+srv://<user>:<password>@cluster0.xxxxx.mongodb.net/`

### Step 2 — Push to GitHub
```bash
git init
git add .
git commit -m "initial commit"
git remote add origin https://github.com/YOUR_USERNAME/event-mgmt.git
git push -u origin main
```

### Step 3 — Deploy on Render (free)
1. Sign up at https://render.com
2. New → Web Service → connect your GitHub repo
3. Build Command: `pip install -r requirements.txt`
4. Start Command: `gunicorn app:app`
5. Environment Variables → add:
   - `MONGO_URI` = your Atlas connection string
6. Deploy ✅

---

## Project Structure
```
event-mgmt/
├── app.py                 # Flask app — all routes (CRUD)
├── requirements.txt       # Python dependencies
├── Procfile               # For Render deployment
└── templates/
    ├── index.html         # List all events (Read)
    ├── add.html           # Create event form
    └── edit.html          # Update event form
```

---

## CRUD Routes

| Route | Method | Operation |
|---|---|---|
| `/` | GET | Read — list all events |
| `/add` | GET | Show create form |
| `/add` | POST | Create — insert to MongoDB |
| `/edit/<id>` | GET | Show pre-filled edit form |
| `/edit/<id>` | POST | Update — `$set` fields in MongoDB |
| `/delete/<id>` | GET | Delete — remove from MongoDB |
