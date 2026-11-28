
from datetime import date, timedelta

from app import db
from app.models import (
    Farmer, Crop, Pest, Inspection, Weather, Treatment
)


def seed_demo_data():

    # FARMERS
    farmer_data = [
        ("Rahul Patil", "9876543210", "Baramati"),
        ("Amit Shinde", "9876543211", "Indapur"),
        ("Suresh Jadhav", "9876543212", "Daund"),
        ("Vijay Pawar", "9876543213", "Shirur"),
        ("Ramesh More", "9876543214", "Phaltan"),
        ("Sunil Gaikwad", "9876543215", "Jejuri"),
        ("Mahesh Deshmukh", "9876543216", "Saswad"),
        ("Prakash Kale", "9876543217", "Pune")
    ]

    farmers = {}

    for name, phone, village in farmer_data:
        farmer = Farmer.query.filter_by(name=name).first()

        if not farmer:
            farmer = Farmer(
                name=name,
                phone=phone,
                village=village
            )
            db.session.add(farmer)

        farmers[name] = farmer

    # CROPS
    crop_data = [
        ("Tomato", "Hybrid", "Rabi", 120),
        ("Cotton", "Bt Cotton", "Kharif", 180),
        ("Soybean", "JS-335", "Kharif", 100),
        ("Sugarcane", "Co-86032", "Annual", 365),
        ("Onion", "N-53", "Rabi", 120),
        ("Wheat", "HD-2967", "Rabi", 120),
        ("Maize", "Hybrid Maize", "Kharif", 110),
        ("Pomegranate", "Bhagwa", "Annual", 240)
    ]

    crops = {}

    for name, variety, season, duration in crop_data:
        crop = Crop.query.filter_by(name=name).first()

        if not crop:
            crop = Crop(
                name=name,
                variety=variety,
                season=season,
                duration_days=duration
            )
            db.session.add(crop)

        crops[name] = crop

    # PESTS
    pest_data = [
        ("Aphids", "Aphidoidea", "Medium",
         "Sap-sucking insects affecting crop growth."),
        ("Whiteflies", "Aleyrodidae", "High",
         "Cause leaf damage and transmit plant viruses."),
        ("Bollworm", "Helicoverpa armigera", "High",
         "Damages cotton bolls and other crops."),
        ("Fruit Borer", "Helicoverpa armigera", "High",
         "Damages fruits and vegetable crops."),
        ("Thrips", "Thysanoptera", "Medium",
         "Cause leaf discoloration and deformation."),
        ("Stem Borer", "Scirpophaga incertulas", "High",
         "Damages stems and growing points."),
        ("White Grubs", "Holotrichia", "Medium",
         "Damage roots below the soil surface."),
        ("Leaf Miner", "Liriomyza", "Low",
         "Creates tunnels inside leaves.")
    ]

    pests = {}

    for name, scientific, severity, description in pest_data:
        pest = Pest.query.filter_by(name=name).first()

        if not pest:
            pest = Pest(
                name=name,
                scientific_name=scientific,
                severity=severity,
                description=description
            )
            db.session.add(pest)

        pests[name] = pest

    db.session.flush()

    # INSPECTIONS
    if Inspection.query.count() == 0:

        locations = [
            "Baramati", "Indapur", "Daund",
            "Shirur", "Phaltan", "Jejuri"
        ]

        crop_names = list(crops.keys())
        farmer_names = list(farmers.keys())
        pest_names = list(pests.keys())

        for i in range(30):
            crop_name = crop_names[i % len(crop_names)]
            farmer_name = farmer_names[i % len(farmer_names)]
            pest_name = pest_names[i % len(pest_names)]

            severity = ["Low", "Medium", "High"][i % 3]

            inspection = Inspection(
                farmer=farmers[farmer_name],
                crop=crops[crop_name],
                pest=pests[pest_name],
                location=locations[i % len(locations)],
                inspection_date=date.today() - timedelta(days=i * 2),
                crop_stage=[
                    "Seedling", "Vegetative",
                    "Flowering", "Harvesting"
                ][i % 4],
                affected_area=round(0.5 + (i % 8) * 0.4, 2),
                severity=severity,
                notes=f"Sample field inspection report {i + 1}"
            )

            db.session.add(inspection)

    db.session.flush()

    # WEATHER
    if Weather.query.count() == 0:

        locations = [
            "Baramati", "Indapur", "Daund",
            "Shirur", "Phaltan"
        ]

        for i in range(30):
            db.session.add(Weather(
                location=locations[i % len(locations)],
                recorded_date=date.today() - timedelta(days=i),
                temperature=round(24 + (i % 10) * 1.2, 1),
                humidity=55 + (i % 30),
                rainfall=round((i % 6) * 2.5, 1),
                wind_speed=round(5 + (i % 8) * 1.5, 1)
            ))

    db.session.flush()

    # TREATMENTS
    if Treatment.query.count() == 0:

        inspections = Inspection.query.order_by(
            Inspection.id
        ).all()

        for i, inspection in enumerate(inspections[::2][:15]):

            db.session.add(Treatment(
                inspection=inspection,
                pesticide_name=[
                    "Neem Oil",
                    "Bio Pesticide",
                    "Emamectin Benzoate"
                ][i % 3],
                application_date=inspection.inspection_date
                    + timedelta(days=1),
                dosage="2 ml per litre",
                cost=round(250 + i * 35, 2),
                effectiveness=[
                    "Effective", "Moderate", "Highly Effective"
                ][i % 3],
                notes="Sample treatment record"
            ))

    db.session.commit()
    print("AgriTrack sample data initialized successfully!")
