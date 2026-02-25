from flask import Flask, render_template, request, redirect, url_for, flash, session
from config import Config, get_db_connection
from models import init_db

app = Flask(__name__)
app.secret_key = Config.SECRET_KEY

# create tables
init_db()

# ---------------- HOME ----------------
@app.route("/")
def home():
    return redirect(url_for("login"))

# ---------------- REGISTER ----------------
@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]

        conn = get_db_connection()
        cursor = conn.cursor()

        cursor.execute("SELECT * FROM users WHERE username=%s", (username,))
        if cursor.fetchone():
            flash("User already exists")
            cursor.close()
            conn.close()
            return redirect(url_for("register"))

        cursor.execute(
            "INSERT INTO users (username, password) VALUES (%s, %s)",
            (username, password)
        )
        conn.commit()
        cursor.close()
        conn.close()

        flash("Registration successful!")
        return redirect(url_for("login"))

    return render_template("register.html")

# ---------------- LOGIN ----------------
@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]

        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)

        cursor.execute(
            "SELECT * FROM users WHERE username=%s AND password=%s",
            (username, password),
        )
        user = cursor.fetchone()

        cursor.close()
        conn.close()

        if user:
            session["user_id"] = user["id"]
            return redirect(url_for("dashboard"))
        else:
            flash("Invalid credentials")

    return render_template("login.html")

# ---------------- DASHBOARD ----------------
@app.route("/dashboard")
def dashboard():
    if "user_id" not in session:
        return redirect(url_for("login"))
    return render_template("dashboard.html")

# ---------------- EVENTS ----------------
@app.route("/events", methods=["GET", "POST"])
def events():
    if "user_id" not in session:
        return redirect(url_for("login"))

    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    if request.method == "POST":
        name = request.form["name"]
        date = request.form["date"]
        location = request.form["location"]
       
        cursor.execute(
        "INSERT INTO events (title, date, location) VALUES (%s, %s, %s)",
         (name, date, location),
        )
        conn.commit()
        flash("Event added!")

    cursor.execute("SELECT * FROM events")
    events = cursor.fetchall()

    cursor.close()
    conn.close()

    return render_template("events.html", events=events)

# ---------------- BOOK EVENT ----------------
@app.route("/book/<int:event_id>")
def book_event(event_id):
    if "user_id" not in session:
        return redirect(url_for("login"))

    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute(
        "INSERT INTO bookings (user_id, event_id) VALUES (%s, %s)",
        (session["user_id"], event_id),
    )
    conn.commit()

    cursor.close()
    conn.close()

    flash("Event booked!")
    return redirect(url_for("bookings"))

# ---------------- BOOKINGS ----------------
@app.route("/bookings")
def bookings():
    if "user_id" not in session:
        return redirect(url_for("login"))

    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    cursor.execute("""
        SELECT bookings.id, events.title, events.date
        FROM bookings
        JOIN events ON bookings.event_id = events.id
        WHERE bookings.user_id=%s
    """, (session["user_id"],))

    bookings = cursor.fetchall()

    cursor.close()
    conn.close()

    return render_template("bookings.html", bookings=bookings)

# ---------------- LOGOUT ----------------
@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("login"))

# ---------------- UPDATE EVENT ----------------
@app.route("/edit_event/<int:event_id>", methods=["GET", "POST"])
def edit_event(event_id):
    if "user_id" not in session:
        return redirect(url_for("login"))

    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    if request.method == "POST":
        name = request.form["name"]
        date = request.form["date"]

        cursor.execute(
            "UPDATE events SET title=%s, date=%s WHERE id=%s",
            (name, date, event_id),
        )
        conn.commit()
        cursor.close()
        conn.close()

        flash("Event updated!")
        return redirect(url_for("events"))

    cursor.execute("SELECT * FROM events WHERE id=%s", (event_id,))
    event = cursor.fetchone()

    cursor.close()
    conn.close()

    return render_template("edit_event.html", event=event)

# ---------------- DELETE EVENT ----------------
@app.route("/delete_event/<int:event_id>")
def delete_event(event_id):
    if "user_id" not in session:
        return redirect(url_for("login"))

    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute("DELETE FROM events WHERE id=%s", (event_id,))
    conn.commit()

    cursor.close()
    conn.close()

    flash("Event deleted!")
    return redirect(url_for("events"))

if __name__ == "__main__":
    app.run(debug=True)