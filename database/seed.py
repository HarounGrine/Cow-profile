from datetime import datetime
from decimal import Decimal
import random

from utils.tag_generator import generate_iso_tag
from faker import Faker


from database.database import SessionLocal
from database.tables import Farm, Herd, Cow, Event

BREEDS = [
    "Holstein",
    "Jersey",
    "Angus",
    "Simmental"
]

HERD_TYPES = [
    "Dairy",
    "Breeding",
    "Calves"
]

COLORS = [
    "black",
    "white",
    "brown",
    "black-white"
]

HORNS = [
    "horned",
    "polled"
]

SEXES = [
    "male",
    "female"
]

EVENTS = [
    "Vaccination",
    "Weight",
    "Health Check",
    "Milk Recording",
    "Breeding",
    "Treatment"
]

from utils.tag_generator import generate_iso_tag

fake = Faker()

HERD_TYPES = [
    "Dairy",
    "Breeding",
    "Calves",
]


def seed_database():

    db = SessionLocal()

    # --------------------------------------------------
    # Prevent duplicate seeding
    # --------------------------------------------------

    if db.query(Farm).first():
        print("Database already contains data.")
        db.close()
        return

    # --------------------------------------------------
    # FARMS
    # --------------------------------------------------

    farms = []

    for i in range(5):

        farm = Farm(
            name=f"{fake.last_name()} Farm",
            owner=fake.name(),
            country="Germany",
            city=fake.city(),
            farm_code=f"{i+1:04d}",
        )

        db.add(farm)
        farms.append(farm)

    db.commit()

    # --------------------------------------------------
    # HERDS
    # --------------------------------------------------

    herds = []

    for farm in farms:

        db.refresh(farm)

        for herd_type in HERD_TYPES:

            herd = Herd(
                farm_id=farm.id,
                name=f"{herd_type} Herd",
                purpose=herd_type,
            )

            db.add(herd)
            herds.append(herd)

    db.commit()

    # --------------------------------------------------
    # COWS
    # --------------------------------------------------

    cows = []

    cow_number = 1

    for herd in herds:

        db.refresh(herd)

        farm = db.query(Farm).filter(Farm.id == herd.farm_id).first()

        for _ in range(random.randint(20, 40)):

            birth = fake.date_between(
                start_date="-10y",
                end_date="-6m",
            )

            purchase = fake.date_between(
                start_date=birth,
                end_date="today",
            )

            cow = Cow(

                herd_id=herd.id,

                iso_tag=generate_iso_tag(
                    country=farm.country,
                    farm_code=farm.farm_code,
                    cow_id=cow_number,
                ),

                breed=random.choice(BREEDS  ),

                sex=random.choice(SEXES),

                birth_date=birth,

                color=random.choice(COLORS),

                horn_status=random.choice(HORNS),

                purchase_price=Decimal(
                    str(round(random.uniform(900, 2500), 2))
                ),

                purchase_date=purchase,
            )

            db.add(cow)
            cows.append(cow)

            cow_number += 1

    db.commit()

    # --------------------------------------------------
    # EVENTS
    # --------------------------------------------------

    db.query(Cow).all()

    for cow in cows:

        db.refresh(cow)

        for _ in range(random.randint(5, 15)):

            event = Event(

                cow_id=cow.id,

                event_type=random.choice(EVENTS),

                event_time=fake.date_time_between(
                    start_date="-2y",
                    end_date="now",
                ),

                recorded_by=random.choice(
                    [
                        "Veterinarian",
                        "Farmer",
                        "Automatic Sensor",
                        "System",
                    ]
                ),

                description=fake.sentence(),
            )

            db.add(event)

    db.commit()

    db.close()

    print("Database successfully seeded!")


if __name__ == "__main__":
    seed_database()