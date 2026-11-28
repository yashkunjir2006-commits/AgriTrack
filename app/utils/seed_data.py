
import pandas as pd
from pathlib import Path
from werkzeug.security import generate_password_hash

from app import create_app, db
from app.models import (
    Farmer, Crop, Pest, Inspection,
    Weather, Treatment, User
)

app = create_app()

DATA_DIR = Path(__file__).resolve().parent.parent / "data"


def seed_database():
    with app.app_context():
        # Prevent duplicate demo records
        if Inspection.query.first():
            print("Demo data already exists. Skipping import.")
            return

        try:
            # Load CSV files
            observations = pd.read_csv(
                DATA_DIR / "agricultural_observations.csv"
            )
            crop_data = pd.read_csv(DATA_DIR / "crops.csv")
            pest_data = pd.read_csv(DATA_DIR / "pests.csv")

            # Create farmers
            farmer_names = {
                "Pune": "Rahul Patil",
                "Baramati": "Suresh Jadhav",
                "Loni": "Amit Shinde",
                "Hadapsar": "Prakash More"
            }

            farmers = {}

            for location, name in farmer_names.items():
                farmer = Farmer(
                    name=name,
                    phone="9000000000",
                    village=location
                )
                db.session.add(farmer)
                farmers[location] = farmer

            # Create crops
            crops = {}

            for _, row in crop_data.iterrows():
                crop = Crop(
                    name=row["crop"],
                    variety=row["variety"],
                    season=row["season"],
                    duration_days=int(row["duration_days"])
                )
                db.session.add(crop)
                crops[row["crop"]] = crop

            # Create pests
            pests = {}

            for _, row in pest_data.iterrows():
                pest = Pest(
                    name=row["pest"],
                    scientific_name=row["scientific_name"],
                    severity=row["common_severity"],
                    description=row["description"]
                )
                db.session.add(pest)
                pests[row["pest"]] = pest

            db.session.flush()

            # Import agricultural observations
            for _, row in observations.iterrows():
                location = row["location"]

                inspection_date = pd.to_datetime(
                    row["date"]
                ).date()

                inspection = Inspection(
                    farmer_id=farmers[location].id,
                    crop_id=crops[row["crop"]].id,
                    pest_id=pests[row["pest"]].id,
                    location=location,
                    inspection_date=inspection_date,
                    crop_stage=row["crop_stage"],
                    affected_area=float(row["affected_area"]),
                    severity=row["severity"],
                    notes="Imported from demonstration dataset."
                )

                db.session.add(inspection)
                db.session.flush()

                # Add weather record
                weather = Weather(
                    location=location,
                    recorded_date=inspection_date,
                    temperature=float(row["temperature"]),
                    humidity=float(row["humidity"]),
                    rainfall=float(row["rainfall"]),
                    wind_speed=5.0
                )

                db.session.add(weather)

                # Add treatment history
                treatment = Treatment(
                    inspection_id=inspection.id,
                    pesticide_name=row["pesticide"],
                    application_date=inspection_date,
                    dosage="As per product label",
                    cost=500.0,
                    effectiveness="Not evaluated",
                    notes="Demonstration treatment record."
                )

                db.session.add(treatment)

            # Create demo admin account
            if not User.query.filter_by(
                username="admin"
            ).first():
                admin = User(
                    username="admin",
                    password_hash=generate_password_hash(
                        "admin123"
                    )
                )
                db.session.add(admin)

            db.session.commit()

            print("\nAgriTrack database populated successfully!")
            print(f"Farmers: {Farmer.query.count()}")
            print(f"Crops: {Crop.query.count()}")
            print(f"Pests: {Pest.query.count()}")
            print(f"Inspections: {Inspection.query.count()}")
            print(f"Weather records: {Weather.query.count()}")
            print(f"Treatments: {Treatment.query.count()}")
            print("\nDemo login:")
            print("Username: admin")
            print("Password: admin123")

        except Exception as error:
            db.session.rollback()
            print("Database seeding failed:", error)
            raise


if __name__ == "__main__":
    seed_database()
