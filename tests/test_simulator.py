from datetime import datetime, timedelta

from models.cow import Cow
from models.passport import CowPassport
from simulation.simulator import simulate_days
from decisions.engine import generate_daily_checklist


def main():

    # Create a sample cow
    cow = Cow(
        cow_id=1,
        breed="Holstein",
        sex="female",
        date_of_birth=datetime(2021, 1, 1).date(),
        color="black",
        horn_status="polled",
        purchase_price=2500,
        purchase_date=datetime(2021, 2, 1).date(),
    )

    # Create passport
    passport = CowPassport(cow)

    # Simulate one year
    simulate_days(
        passport,
        days=365,
        #start_time = datetime.now() - timedelta(days=365),
    )

    print("=" * 60)
    print("COW SUMMARY")
    print("=" * 60)

    print(f"Cow ID: {passport.cow.id}")
    print(f"Breed: {passport.cow.breed}")
    print(f"Age: {passport.cow.age_in_years} years")

    print()

    print("CURRENT STATUS")
    print("-" * 60)

    print("Weight:", passport.current_weight())
    print("Health:", passport.current_health())
    print("Milk:", passport.current_milk())
    print("Pregnant:", passport.is_pregnant())

    print()

    print("STATISTICS")
    print("-" * 60)

    print("Total events:", len(passport.get_events()))
    print("Weight events:", len(passport.get_events_by_type("weight_update")))
    print("Milk events:", len(passport.get_events_by_type("milk_production")))
    print("Health events:", len(passport.get_events_by_type("health_update")))
    print("Treatment events:", len(passport.get_events_by_type("treatment")))
    print("Vaccination events:", len(passport.get_events_by_type("vaccination")))

    print()

    print("MILK SUMMARY")
    print("-" * 60)

    print(passport.lifetime_milk_data())

    print()

    print("TREATMENT COST")
    print("-" * 60)

    print(passport.total_treatment_cost())

    print()

    print("RECOMMENDATIONS")
    print("-" * 60)

    recommendations = generate_daily_checklist(passport)

    if recommendations:
        for r in recommendations:
            print(r)
    else:
        print("No recommendations")

    print()

    print("LAST 10 EVENTS")
    print("-" * 60)

    for event in passport.get_events()[-10:]:

        print(
            event.event_time,
            "|",
            event.event_type,
            "|",
            event.details
        )


if __name__ == "__main__":
    main()