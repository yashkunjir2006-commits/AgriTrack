
from datetime import datetime
from app import db


class Farmer(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    phone = db.Column(db.String(20))
    village = db.Column(db.String(100))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)


class Crop(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    variety = db.Column(db.String(100))
    season = db.Column(db.String(50))
    duration_days = db.Column(db.Integer)


class Pest(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    scientific_name = db.Column(db.String(150))
    severity = db.Column(db.String(30))
    description = db.Column(db.Text)


class Inspection(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    farmer_id = db.Column(db.Integer, db.ForeignKey("farmer.id"))
    crop_id = db.Column(db.Integer, db.ForeignKey("crop.id"))
    pest_id = db.Column(db.Integer, db.ForeignKey("pest.id"))

    location = db.Column(db.String(150))
    inspection_date = db.Column(db.Date, nullable=False)
    crop_stage = db.Column(db.String(100))
    affected_area = db.Column(db.Float, default=0)
    severity = db.Column(db.String(30))
    notes = db.Column(db.Text)

    farmer = db.relationship("Farmer", backref="inspections")
    crop = db.relationship("Crop", backref="inspections")
    pest = db.relationship("Pest", backref="inspections")


class Weather(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    location = db.Column(db.String(150), nullable=False)
    recorded_date = db.Column(db.Date, nullable=False)
    temperature = db.Column(db.Float)
    humidity = db.Column(db.Float)
    rainfall = db.Column(db.Float)
    wind_speed = db.Column(db.Float)


class Treatment(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    inspection_id = db.Column(
        db.Integer, db.ForeignKey("inspection.id")
    )
    pesticide_name = db.Column(db.String(150), nullable=False)
    application_date = db.Column(db.Date, nullable=False)
    dosage = db.Column(db.String(100))
    cost = db.Column(db.Float, default=0)
    effectiveness = db.Column(db.String(50))
    notes = db.Column(db.Text)

    inspection = db.relationship(
        "Inspection", backref="treatments"
    )


class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(100), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
