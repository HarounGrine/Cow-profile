
from models.cow import Cow
from models.event import Event


class CowPassport:

    def __init__(self, cow: Cow):
        self.cow    = cow
        self.events = []

    # ── Event management ─────────────────────────────────────────────────────

    def add_event(self, event: Event):
        if event.cow_id != self.cow.id:
            raise ValueError(
                f"Event cow_id {event.cow_id} does not match "
                f"passport cow_id {self.cow.id}"
            )
        self.events.append(event)
        self.events.sort(
            key=lambda e: e.event_time if e.event_time else float('inf')
        )

    def get_events_by_type(self, event_type):
        filtered = [e for e in self.events if e.event_type == event_type]
        return sorted(
            filtered,
            key=lambda e: e.event_time if e.event_time else float('inf')
        )

    def latest_event(self, event_type):
        filtered = [e for e in self.events if e.event_type == event_type]
        if not filtered:
            return None
        return max(
            filtered,
            key=lambda e: e.event_time if e.event_time else float('-inf')
        )

    # ── Current state accessors ───────────────────────────────────────────────

    def current_weight(self):
        e = self.latest_event("weight_update")
        return e.details.get("weight_kg") if e else None

    def current_health(self):
        e = self.latest_event("health_update")
        return e.details if e else None

    def current_temperature(self):
        e = self.latest_event("health_update")
        return e.details.get("temperature") if e else None

    def current_location(self):
        e = self.latest_event("location_update")
        return e.details.get("location") if e else None

    def current_milk(self):
        e = self.latest_event("milk_production")
        if not e:
            return None
        return {
            "liters":      e.details.get("liters"),
            "fat_pct":     e.details.get("fat_pct"),
            "protein_pct": e.details.get("protein_pct"),
            "scc":         e.details.get("scc"),
        }

    def is_pregnant(self):
        e = self.latest_event("pregnancy_update")
        return e.details.get("is_pregnant") if e else None

    def expected_calving_date(self):
        e = self.latest_event("pregnancy_update")
        if e and e.details.get("is_pregnant"):
            return e.details.get("expected_calving_date")
        return None

    # ── History & financials ──────────────────────────────────────────────────

    def treatment_history(self):
        return self.get_events_by_type("treatment")

    def vaccination_history(self):
        return self.get_events_by_type("vaccination")

    def total_treatment_cost(self):
        return sum(
            e.details.get("cost", 0)
            for e in self.get_events_by_type("treatment")
        )

    def total_vaccination_cost(self):
        return sum(
            e.details.get("cost", 0)
            for e in self.get_events_by_type("vaccination")
        )

    def total_vet_cost(self):
        return self.total_treatment_cost() + self.total_vaccination_cost()

    # ── Milk data ─────────────────────────────────────────────────────────────

    def lifetime_milk_data(self):
        milk_events = self.get_events_by_type("milk_production")
        if not milk_events:
            return {
                "total_liters":    0,
                "avg_fat_pct":     0,
                "avg_protein_pct": 0,
                "avg_scc":         0,
                "readings":        [],
            }
        total     = sum(e.details.get("liters", 0) for e in milk_events)
        avg_fat   = sum(e.details.get("fat_pct", 0) for e in milk_events) / len(milk_events)
        avg_prot  = sum(e.details.get("protein_pct", 0) for e in milk_events) / len(milk_events)
        avg_scc   = sum(e.details.get("scc", 0) for e in milk_events) / len(milk_events)
        readings  = [
            {
                "time":        e.event_time,
                "liters":      e.details.get("liters"),
                "fat_pct":     e.details.get("fat_pct"),
                "protein_pct": e.details.get("protein_pct"),
                "scc":         e.details.get("scc"),
            }
            for e in milk_events
        ]
        return {
            "total_liters":    total,
            "avg_fat_pct":     round(avg_fat, 2),
            "avg_protein_pct": round(avg_prot, 2),
            "avg_scc":         round(avg_scc, 0),
            "readings":        readings,
        }

    # ── Weight history ────────────────────────────────────────────────────────

    def weight_history(self):
        return [
            {"time": e.event_time, "weight_kg": e.details.get("weight_kg")}
            for e in self.get_events_by_type("weight_update")
        ]

    # ── Summary ───────────────────────────────────────────────────────────────

    def current_status(self):
        return {
            "weight_kg":      self.current_weight(),
            "health":         self.current_health(),
            "temperature":    self.current_temperature(),
            "milk":           self.current_milk(),
            "is_pregnant":    self.is_pregnant(),
            "calving_date":   self.expected_calving_date(),
            "location":       self.current_location(),
        }

    def summary(self):
        return {
            "cow_id":               self.cow.id,
            "iso_tag":              self.cow.iso_tag,
            "breed":                self.cow.breed,
            "age_months":           self.cow.age_in_months,
            "age_years":            self.cow.age_in_years,
            "purchase_price":       self.cow.purchase_price,
            "total_vet_cost":       self.total_vet_cost(),
            "current_status":       self.current_status(),
            "treatment_history":    self.treatment_history(),
            "vaccination_history":  self.vaccination_history(),
            "lifetime_milk_data":   self.lifetime_milk_data(),
            "weight_history":       self.weight_history(),
        }
    def get_events(self):

        return self.events