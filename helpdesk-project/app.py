from flask import Flask, render_template, request, redirect, url_for
import firebase_admin
from firebase_admin import credentials, firestore

app = Flask(_name_)

cred = credentials.Certificate("firebase/firebase_fig.json")
firebase_admin.initialize_app(cred)
db = firestore.client()

@app.route("/")
def login():
    return render_template("login.html")

@app.route("/register")
def register():
    return render_template("register.html")

@app.route("/register_user", methods=["POST"])
def register_user():
    db.collection("users").add({
        "name": request.form["name"],
        "email": request.form["email"],
        "password": request.form["password"],
        "role": "user"
    })
    return redirect("/")

@app.route("/login_user", methods=["POST"])
def login_user():
    email = request.form["email"]
    password = request.form["password"]

    users = db.collection("users").stream()
    for u in users:
        data = u.to_dict()
        if data["email"] == email and data["password"] == password:
            if data["role"] == "admin":
                return redirect("/admin")
            else:
                return redirect("/user")

    return "Invalid Login"

@app.route("/user")
def user_dashboard():
    tickets = [t.to_dict() for t in db.collection("tickets").stream()]
    return render_template("user_dashboard.html", tickets=tickets)

@app.route("/admin")
def admin_dashboard():
    tickets = [t.to_dict() for t in db.collection("tickets").stream()]
    return render_template("admin_dashboard.html", tickets=tickets)

@app.route("/create_ticket", methods=["POST"])
def create_ticket():
    db.collection("tickets").add({
        "title": request.form["title"],
        "description": request.form["description"],
        "status": "Open"
    })
    return redirect("/user")

@app.route("/update_status", methods=["POST"])
def update_status():
    ticket_id = request.form["id"]
    db.collection("tickets").document(ticket_id).update({
        "status": request.form["status"]
    })
    return redirect("/admin")

if _name_ == "_main_":
    app.run(debug=True)