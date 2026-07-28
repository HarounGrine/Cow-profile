from sqlalchemy.orm import Session

from database.tables import Farm, Herd, Cow, Event


# ======================================================
# BASE REPOSITORY
# ======================================================

class BaseRepository:

    model = None

    def __init__(self, db: Session):
        self.db = db

    def get_all(self):
        return self.db.query(self.model).all()

    def get_by_id(self, id: int):
        return (
            self.db.query(self.model)
            .filter(self.model.id == id)
            .first()
        )

    def save(self, obj):
        self.db.add(obj)
        self.db.commit()
        self.db.refresh(obj)
        return obj

    def update(self):
        self.db.commit()

    def delete(self, id: int):
        obj = self.get_by_id(id)

        if obj:
            self.db.delete(obj)
            self.db.commit()
            return True

        return False


# ======================================================
# FARM REPOSITORY
# ======================================================

class FarmRepository(BaseRepository):

    model = Farm

    def __init__(self, db: Session):
        super().__init__(db)

    def get_by_name(self, name: str):
        return (
            self.db.query(Farm)
            .filter(Farm.name == name)
            .first()
        )

    def get_by_country(self, country: str):
        return (
            self.db.query(Farm)
            .filter(Farm.country == country)
            .all()
        )


# ======================================================
# HERD REPOSITORY
# ======================================================

class HerdRepository(BaseRepository):

    model = Herd

    def __init__(self, db: Session):
        super().__init__(db)

    def get_by_farm(self, farm_id: int):
        return (
            self.db.query(Herd)
            .filter(Herd.farm_id == farm_id)
            .all()
        )


# ======================================================
# COW REPOSITORY
# ======================================================

class CowRepository(BaseRepository):

    model = Cow

    def __init__(self, db: Session):
        super().__init__(db)

    def get_by_iso_tag(self, iso_tag: str):
        return (
            self.db.query(Cow)
            .filter(Cow.iso_tag == iso_tag)
            .first()
        )

    def get_by_herd(self, herd_id: int):
        return (
            self.db.query(Cow)
            .filter(Cow.herd_id == herd_id)
            .all()
        )

    def get_by_breed(self, breed: str):
        return (
            self.db.query(Cow)
            .filter(Cow.breed == breed)
            .all()
        )

    def search(self, text: str):
        return (
            self.db.query(Cow)
            .filter(Cow.iso_tag.contains(text))
            .all()
        )


# ======================================================
# EVENT REPOSITORY
# ======================================================

class EventRepository(BaseRepository):

    model = Event

    def __init__(self, db: Session):
        super().__init__(db)

    def get_events_for_cow(self, cow_id: int):
        return (
            self.db.query(Event)
            .filter(Event.cow_id == cow_id)
            .order_by(Event.event_time.desc())
            .all()
        )

    def get_latest_event(self, cow_id: int):
        return (
            self.db.query(Event)
            .filter(Event.cow_id == cow_id)
            .order_by(Event.event_time.desc())
            .first()
        )