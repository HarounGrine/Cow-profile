import random
from datetime import datetime, timedelta,date

from models.event import Event


DEFAULT_PROBABILITIES = {
    "weight_update": 0.15,
    "milk_production": 0.95,
    "health_update": 0.10,
    "pregnancy_update": 0.02,
    "location_update": 0.08,
    "treatment": 0.03,
    "vaccination": 0.01,
}

def build_weight_event(passport, date):

    previous = passport.current_weight() or 420

    new_weight = previous + random.uniform(-1, 2)

    return Event(
        cow_id=passport.cow.id,
        event_type="weight_update",
        details={
            "weight_kg": round(new_weight,1)
        },
        event_time=date,    
    )

def build_milk_event(passport, date):

    previous = passport.current_milk()

    if previous:

        liters = previous["liters"] + random.uniform(-0.8,0.8)

    else:

        liters = random.uniform(26,34)

    liters=max(0,liters)

    return Event(
        passport.cow.id,
        "milk_production",
        details={
        
            "liters":round(liters,1),
            "fat_pct":round(random.uniform(3.6,4.5),2),
            "protein_pct":round(random.uniform(3.1,3.8),2),
            "scc":random.randint(120,220)
        },  
        event_time=date
    )
def build_health_event(passport,date):

    healthy=random.random()>0.05

    return Event(
        passport.cow.id,
        "health_update",
        details={
            "status":"healthy" if healthy else "sick",
            "temperature":38.4 if healthy else 40.2,
            "notes":"Routine inspection"
        },
        event_time=date
    )

def build_pregnancy_event(passport,date):

    pregnant=random.random()<0.25

    return Event(
        passport.cow.id,
        "pregnancy_update",
        details={
            "is_pregnant":pregnant,
            "expected_calving_date":
                (date+timedelta(days=280)).date()
                if pregnant else None
        },
        event_time=date 
    )

def build_treatment_event(passport,date):

    return Event(
        passport.cow.id,
        "treatment",
        details={
            "medicine_name":"Oxytetracycline",
            "dose":"20 ml",
            "reason":"Mastitis",
            "cost":75
        },
        event_time=date
    )

def build_location_event(passport,date):

    locations=["Pasture A","Pasture B","Barn 1","Barn 2"]

    return Event(
        passport.cow.id,
        "location_update",
        details={
            "location":random.choice(locations)
        },
        event_time=date 
    )

def build_vaccination_event(passport,date):

    return Event(
        passport.cow.id,
        "vaccination",
        details={
            "vaccine_name":"IBR",
            "next_due_date":date+timedelta(days=365),
            "cost":35
        },      
        event_time=date
    )

EVENT_BUILDERS = {

    "weight_update":build_weight_event,

    "milk_production":build_milk_event,

    "health_update":build_health_event,

    "pregnancy_update":build_pregnancy_event,

    "treatment":build_treatment_event,

    "vaccination":build_vaccination_event,

    "location_update":build_location_event,
}

def simulate_day(passport,date):

    generated=[]

    for event_type,probability in DEFAULT_PROBABILITIES.items():

        if random.random()<probability:

            event=EVENT_BUILDERS[event_type](passport,date)

            passport.add_event(event)

            generated.append(event)

    return generated

def simulate_days(passport,days):

    today=datetime.now()-timedelta(days=days)

    for _ in range(days):

        simulate_day(passport,today)

        today+=timedelta(days=1)

