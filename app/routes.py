
from datetime import date, datetime
from flask import (
    Blueprint, render_template, request,
    redirect, url_for, flash, session
)
from werkzeug.security import generate_password_hash, check_password_hash
from sqlalchemy import func

from app import db
from app.models import (
    Farmer, Crop, Pest, Inspection,
    Weather, Treatment, User
)

main = Blueprint("main", __name__)


# -------------------------
# HELPER FUNCTIONS
# -------------------------

def parse_date(value):
    try:
        return datetime.strptime(value, "%Y-%m-%d").date()
    except (ValueError, TypeError):
        return date.today()


def parse_float(value, default=0):
    try:
        return float(value) if value else default
    except (ValueError, TypeError):
        return default


def get_dashboard_stats():
    return {
        "total_inspections": Inspection.query.count(),
        "total_farmers": Farmer.query.count(),
        "total_crops": Crop.query.count(),
        "total_pests": Pest.query.count(),
        "total_treatments": Treatment.query.count(),
        "high_severity": Inspection.query.filter_by(
            severity="High"
        ).count()
    }


# -------------------------
# DASHBOARD
# -------------------------

@main.route("/")
@main.route("/dashboard")
def dashboard():
    stats = get_dashboard_stats()

    recent_inspections = (
        Inspection.query
        .order_by(Inspection.inspection_date.desc())
        .limit(6).all()
    )

    severity_data = (
        db.session.query(
            Inspection.severity,
            func.count(Inspection.id)
        )
        .group_by(Inspection.severity)
        .all()
    )

    crop_data = (
        db.session.query(
            Crop.name,
            func.count(Inspection.id)
        )
        .outerjoin(Inspection, Inspection.crop_id == Crop.id)
        .group_by(Crop.id)
        .all()
    )

    return render_template(
        "dashboard.html",
        stats=stats,
        recent_inspections=recent_inspections,
        severity_labels=[x[0] or "Unknown" for x in severity_data],
        severity_values=[x[1] for x in severity_data],
        crop_labels=[x[0] for x in crop_data],
        crop_values=[x[1] for x in crop_data]
    )


# -------------------------
# LOGIN AND LOGOUT
# -------------------------

@main.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")

        user = User.query.filter_by(username=username).first()

        if user and check_password_hash(user.password_hash, password):
            session["user_id"] = user.id
            session["username"] = user.username
            flash("Welcome to AgriTrack!", "success")
            return redirect(url_for("main.dashboard"))

        flash("Invalid username or password.", "danger")

    return render_template("login.html")


@main.route("/logout")
def logout():
    session.clear()
    flash("You have been logged out.", "success")
    return redirect(url_for("main.login"))


# -------------------------
# FARMERS
# -------------------------

@main.route("/farmers")
def farmers():
    all_farmers = Farmer.query.order_by(Farmer.name).all()
    return render_template("farmers.html", farmers=all_farmers)


@main.route("/farmers/add", methods=["POST"])
def add_farmer():
    farmer = Farmer(
        name=request.form.get("name", "").strip(),
        phone=request.form.get("phone", "").strip(),
        village=request.form.get("village", "").strip()
    )

    if not farmer.name:
        flash("Farmer name is required.", "danger")
    else:
        db.session.add(farmer)
        db.session.commit()
        flash("Farmer added successfully.", "success")

    return redirect(url_for("main.farmers"))


# -------------------------
# INSPECTIONS
# -------------------------

@main.route("/inspections")
def inspections():
    all_inspections = Inspection.query.order_by(
        Inspection.inspection_date.desc()
    ).all()

    return render_template(
        "inspections.html",
        inspections=all_inspections
    )


@main.route("/inspections/add", methods=["GET", "POST"])
def inspection_form():
    if request.method == "POST":
        inspection = Inspection(
            farmer_id=request.form.get("farmer_id") or None,
            crop_id=request.form.get("crop_id") or None,
            pest_id=request.form.get("pest_id") or None,
            location=request.form.get("location", "").strip(),
            inspection_date=parse_date(
                request.form.get("inspection_date")
            ),
            crop_stage=request.form.get("crop_stage", ""),
            affected_area=parse_float(
                request.form.get("affected_area")
            ),
            severity=request.form.get("severity", "Low"),
            notes=request.form.get("notes", "")
        )

        if not inspection.location:
            flash("Location is required.", "danger")
        else:
            db.session.add(inspection)
            db.session.commit()
            flash("Inspection report saved.", "success")
            return redirect(url_for("main.inspections"))

    return render_template(
        "inspection_form.html",
        farmers=Farmer.query.all(),
        crops=Crop.query.all(),
        pests=Pest.query.all()
    )


@main.route("/inspections/delete/<int:id>", methods=["POST"])
def delete_inspection(id):
    inspection = db.session.get(Inspection, id)

    if inspection:
        Treatment.query.filter_by(inspection_id=id).delete()
        db.session.delete(inspection)
        db.session.commit()
        flash("Inspection deleted.", "success")
    else:
        flash("Inspection not found.", "danger")

    return redirect(url_for("main.inspections"))


# -------------------------
# CROPS
# -------------------------

@main.route("/crops")
def crops():
    all_crops = Crop.query.order_by(Crop.name).all()
    return render_template("crops.html", crops=all_crops)


@main.route("/crops/add", methods=["POST"])
def add_crop():
    name = request.form.get("name", "").strip()

    if not name:
        flash("Crop name is required.", "danger")
    else:
        crop = Crop(
            name=name,
            variety=request.form.get("variety", "").strip(),
            season=request.form.get("season", "").strip(),
            duration_days=int(
                request.form.get("duration_days") or 0
            )
        )
        db.session.add(crop)
        db.session.commit()
        flash("Crop added successfully.", "success")

    return redirect(url_for("main.crops"))


# -------------------------
# PESTS
# -------------------------

@main.route("/pests")
def pests():
    all_pests = Pest.query.order_by(Pest.name).all()
    return render_template("pests.html", pests=all_pests)


@main.route("/pests/add", methods=["POST"])
def add_pest():
    name = request.form.get("name", "").strip()

    if not name:
        flash("Pest name is required.", "danger")
    else:
        pest = Pest(
            name=name,
            scientific_name=request.form.get("scientific_name", ""),
            severity=request.form.get("severity", "Medium"),
            description=request.form.get("description", "")
        )
        db.session.add(pest)
        db.session.commit()
        flash("Pest added successfully.", "success")

    return redirect(url_for("main.pests"))


# -------------------------
# WEATHER
# -------------------------

@main.route("/weather")
def weather():
    records = Weather.query.order_by(
        Weather.recorded_date.desc()
    ).all()

    return render_template("weather.html", weather_records=records)


@main.route("/weather/add", methods=["POST"])
def add_weather():
    location = request.form.get("location", "").strip()

    if not location:
        flash("Location is required.", "danger")
    else:
        record = Weather(
            location=location,
            recorded_date=parse_date(
                request.form.get("recorded_date")
            ),
            temperature=parse_float(
                request.form.get("temperature")
            ),
            humidity=parse_float(
                request.form.get("humidity")
            ),
            rainfall=parse_float(
                request.form.get("rainfall")
            ),
            wind_speed=parse_float(
                request.form.get("wind_speed")
            )
        )
        db.session.add(record)
        db.session.commit()
        flash("Weather record added.", "success")

    return redirect(url_for("main.weather"))


# -------------------------
# TREATMENTS
# -------------------------

@main.route("/treatments")
def treatments():
    records = Treatment.query.order_by(
        Treatment.application_date.desc()
    ).all()

    return render_template(
        "treatments.html",
        treatments=records,
        inspections=Inspection.query.all()
    )


@main.route("/treatments/add", methods=["POST"])
def add_treatment():
    pesticide = request.form.get("pesticide_name", "").strip()

    if not pesticide:
        flash("Pesticide name is required.", "danger")
    else:
        treatment = Treatment(
            inspection_id=request.form.get("inspection_id") or None,
            pesticide_name=pesticide,
            application_date=parse_date(
                request.form.get("application_date")
            ),
            dosage=request.form.get("dosage", ""),
            cost=parse_float(request.form.get("cost")),
            effectiveness=request.form.get("effectiveness", ""),
            notes=request.form.get("notes", "")
        )
        db.session.add(treatment)
        db.session.commit()
        flash("Treatment record added.", "success")

    return redirect(url_for("main.treatments"))


# -------------------------
# ANALYTICS
# -------------------------

@main.route("/analytics")
def analytics():
    inspections = Inspection.query.all()

    severity_data = (
        db.session.query(
            Inspection.severity,
            func.count(Inspection.id)
        )
        .group_by(Inspection.severity)
        .all()
    )

    location_data = (
        db.session.query(
            Inspection.location,
            func.count(Inspection.id)
        )
        .group_by(Inspection.location)
        .all()
    )

    crop_data = (
        db.session.query(
            Crop.name,
            func.count(Inspection.id)
        )
        .outerjoin(Inspection, Inspection.crop_id == Crop.id)
        .group_by(Crop.id)
        .all()
    )

    return render_template(
        "analytics.html",
        inspections=inspections,
        severity_labels=[x[0] or "Unknown" for x in severity_data],
        severity_values=[x[1] for x in severity_data],
        location_labels=[x[0] for x in location_data],
        location_values=[x[1] for x in location_data],
        crop_labels=[x[0] for x in crop_data],
        crop_values=[x[1] for x in crop_data]
    )


# -------------------------
# DATA MANAGEMENT
# -------------------------

@main.route("/data-management")
def data_management():
    return render_template(
        "data_management.html",
        farmers=Farmer.query.count(),
        crops=Crop.query.count(),
        pests=Pest.query.count(),
        inspections=Inspection.query.count(),
        weather=Weather.query.count(),
        treatments=Treatment.query.count()
    )


# -------------------------
# CREATE DEMO ADMIN
# -------------------------

@main.route("/setup-admin")
def setup_admin():
    existing_user = User.query.filter_by(
        username="admin"
    ).first()

    if existing_user:
        return "Admin account already exists."

    admin = User(
        username="admin",
        password_hash=generate_password_hash("admin123")
    )

    db.session.add(admin)
    db.session.commit()

    return "Admin created. Username: admin | Password: admin123"
