from functools import wraps
from math import radians, sin, cos, sqrt, atan2

from flask import Flask, render_template, request, redirect, url_for, session, flash
from werkzeug.security import generate_password_hash, check_password_hash

from db import query
from ml_predict import predict_diseases, SYMPTOMS, SPECIALITY_MAP, pretty

app = Flask(__name__)
app.secret_key = "change-this-secret-key"   # any long random text

SPECIALITIES = sorted(set(SPECIALITY_MAP.values()))


# ---------- helper functions ----------
def login_required(f):
    @wraps(f)
    def wrapper(*args, **kwargs):
        if "user_id" not in session:
            flash("Please log in first.", "error")
            return redirect(url_for("login"))
        return f(*args, **kwargs)
    return wrapper


def admin_required(f):
    @wraps(f)
    def wrapper(*args, **kwargs):
        if session.get("role") != "admin":
            flash("Admin access only.", "error")
            return redirect(url_for("login"))
        return f(*args, **kwargs)
    return wrapper


def distance_km(lat1, lon1, lat2, lon2):
    """Haversine formula: straight-line distance between two GPS points."""
    r = 6371
    dlat, dlon = radians(lat2 - lat1), radians(lon2 - lon1)
    a = sin(dlat / 2) ** 2 + cos(radians(lat1)) * cos(radians(lat2)) * sin(dlon / 2) ** 2
    return round(r * 2 * atan2(sqrt(a), sqrt(1 - a)), 1)


def to_float(value):
    try:
        return float(value)
    except (TypeError, ValueError):
        return None


@app.context_processor
def inject_helpers():
    return {"pretty": pretty}


# ---------- public pages ----------
@app.route("/")
def index():
    stats = query("SELECT COUNT(*) AS total FROM hospitals", one=True)
    return render_template("index.html", total_hospitals=stats["total"])


@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        name = request.form["name"].strip()
        email = request.form["email"].strip().lower()
        password = request.form["password"]
        city = request.form.get("city", "").strip()

        if len(password) < 6:
            flash("Password must be at least 6 characters.", "error")
        elif query("SELECT id FROM users WHERE email=%s", (email,), one=True):
            flash("This email is already registered. Please log in.", "error")
        else:
            query("INSERT INTO users (name,email,password,city) VALUES (%s,%s,%s,%s)",
                  (name, email, generate_password_hash(password), city), commit=True)
            flash("Account created. Please log in.", "success")
            return redirect(url_for("login"))
    return render_template("register.html")


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form["email"].strip().lower()
        user = query("SELECT * FROM users WHERE email=%s", (email,), one=True)
        if user and check_password_hash(user["password"], request.form["password"]):
            session["user_id"] = user["id"]
            session["name"] = user["name"]
            session["role"] = user["role"]
            session["city"] = user["city"] or ""
            return redirect(url_for("admin_home" if user["role"] == "admin" else "checker"))
        flash("Wrong email or password.", "error")
    return render_template("login.html")


@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("index"))


# ---------- patient pages ----------
@app.route("/checker")
@login_required
def checker():
    return render_template("checker.html", symptoms=SYMPTOMS)


@app.route("/predict", methods=["POST"])
@login_required
def predict():
    selected = request.form.getlist("symptoms")
    if len(selected) < 2:
        flash("Please select at least 2 symptoms.", "error")
        return redirect(url_for("checker"))

    predictions = predict_diseases(selected)
    top_speciality = predictions[0]["speciality"]

    user_lat = to_float(request.form.get("lat"))
    user_lon = to_float(request.form.get("lon"))
    city = request.form.get("city", "").strip()

    hospitals = query("SELECT * FROM hospitals WHERE specialities LIKE %s",
                      ("%" + top_speciality + "%",))

    for h in hospitals:
        h["distance"] = None
        if user_lat is not None and user_lon is not None and h["latitude"] is not None:
            h["distance"] = distance_km(user_lat, user_lon, h["latitude"], h["longitude"])

    if user_lat is not None:                     # we know the location -> nearest first
        hospitals.sort(key=lambda h: (h["distance"] is None, h["distance"] or 0))
    else:                                        # no location -> same city first, then best rating
        hospitals.sort(key=lambda h: (h["city"].lower() != city.lower(), -float(h["rating"])))

    return render_template("results.html", predictions=predictions, hospitals=hospitals,
                           selected=selected, has_location=user_lat is not None, city=city)


@app.route("/hospitals")
@login_required
def hospitals():
    speciality = request.args.get("speciality", "")
    city = request.args.get("city", "").strip()
    sort = request.args.get("sort", "rating")

    sql, params = "SELECT * FROM hospitals WHERE 1=1", []
    if speciality:
        sql += " AND specialities LIKE %s"
        params.append("%" + speciality + "%")
    if city:
        sql += " AND city LIKE %s"
        params.append("%" + city + "%")
    sql += " ORDER BY name" if sort == "name" else " ORDER BY rating DESC"

    return render_template("hospitals.html", hospitals=query(sql, tuple(params)),
                           specialities=SPECIALITIES, speciality=speciality, city=city, sort=sort)


@app.route("/hospital/<int:hospital_id>", methods=["GET", "POST"])
@login_required
def hospital_detail(hospital_id):
    hospital = query("SELECT * FROM hospitals WHERE id=%s", (hospital_id,), one=True)
    if not hospital:
        flash("Hospital not found.", "error")
        return redirect(url_for("hospitals"))

    if request.method == "POST":
        rating = int(request.form["rating"])
        comment = request.form.get("comment", "").strip()[:300]
        if 1 <= rating <= 5:
            query("INSERT INTO reviews (hospital_id,user_id,rating,comment) VALUES (%s,%s,%s,%s)",
                  (hospital_id, session["user_id"], rating, comment), commit=True)
            # update the hospital's average rating
            query("UPDATE hospitals SET rating=(SELECT ROUND(AVG(rating),1) FROM reviews WHERE hospital_id=%s) "
                  "WHERE id=%s", (hospital_id, hospital_id), commit=True)
            flash("Thank you for your review!", "success")
        return redirect(url_for("hospital_detail", hospital_id=hospital_id))

    reviews = query("SELECT r.*, u.name FROM reviews r JOIN users u ON u.id=r.user_id "
                    "WHERE hospital_id=%s ORDER BY r.created_at DESC", (hospital_id,))
    return render_template("hospital_detail.html", hospital=hospital, reviews=reviews)


@app.route("/compare")
@login_required
def compare():
    ids = request.args.getlist("ids")[:3]
    if len(ids) < 2:
        flash("Select 2 or 3 hospitals to compare.", "error")
        return redirect(url_for("hospitals"))
    marks = ",".join(["%s"] * len(ids))
    chosen = query(f"SELECT * FROM hospitals WHERE id IN ({marks})", tuple(ids))
    return render_template("compare.html", hospitals=chosen)


# ---------- admin panel ----------
@app.route("/admin")
@admin_required
def admin_home():
    return render_template("admin/dashboard.html",
                           hospitals=query("SELECT * FROM hospitals ORDER BY id DESC"),
                           user_count=query("SELECT COUNT(*) AS c FROM users WHERE role='patient'", one=True)["c"])


def read_hospital_form():
    return (
        request.form["name"].strip(), request.form["city"].strip(), request.form["address"].strip(),
        request.form["phone"].strip(), to_float(request.form.get("latitude")),
        to_float(request.form.get("longitude")), ",".join(request.form.getlist("specialities")),
        int(request.form.get("beds") or 0), 1 if request.form.get("emergency") else 0,
    )


@app.route("/admin/add", methods=["GET", "POST"])
@admin_required
def admin_add():
    if request.method == "POST":
        data = read_hospital_form()
        if not data[6]:
            flash("Choose at least one speciality.", "error")
        else:
            query("INSERT INTO hospitals (name,city,address,phone,latitude,longitude,specialities,beds,emergency) "
                  "VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s)", data, commit=True)
            flash("Hospital added.", "success")
            return redirect(url_for("admin_home"))
    return render_template("admin/form.html", hospital=None, specialities=SPECIALITIES)


@app.route("/admin/edit/<int:hospital_id>", methods=["GET", "POST"])
@admin_required
def admin_edit(hospital_id):
    hospital = query("SELECT * FROM hospitals WHERE id=%s", (hospital_id,), one=True)
    if request.method == "POST":
        query("UPDATE hospitals SET name=%s,city=%s,address=%s,phone=%s,latitude=%s,longitude=%s,"
              "specialities=%s,beds=%s,emergency=%s WHERE id=%s", read_hospital_form() + (hospital_id,), commit=True)
        flash("Hospital updated.", "success")
        return redirect(url_for("admin_home"))
    return render_template("admin/form.html", hospital=hospital, specialities=SPECIALITIES)


@app.route("/admin/delete/<int:hospital_id>", methods=["POST"])
@admin_required
def admin_delete(hospital_id):
    query("DELETE FROM hospitals WHERE id=%s", (hospital_id,), commit=True)
    flash("Hospital deleted.", "success")
    return redirect(url_for("admin_home"))


if __name__ == "__main__":
    app.run(debug=True)
