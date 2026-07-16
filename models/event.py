import uuid
from datetime import datetime
from config.constants import EVENT_TYPES

EXPECTED_DETAILS = {
    "weight_update":    ["weight_kg"],
    "milk_production":  ["liters", "fat_pct", "protein_pct", "scc"],
    "health_update":    ["status", "notes", "temperature"],
    "pregnancy_update": ["is_pregnant", "expected_calving_date"],
    "location_update":  ["location"],
    "treatment":        ["medicine_name", "dose", "reason", "cost"],
    "vaccination":      ["vaccine_name", "next_due_date", "cost"],
}


class Event:

    def __init__(self, cow_id, event_type, details=None,
                 event_time=None, recorded_by="system"):

        if event_type not in EVENT_TYPES:
            raise ValueError(f"Invalid event type: {event_type}. "
                             f"Valid types: {EVENT_TYPES}")

        self.event_id    = uuid.uuid4()
        self.cow_id      = cow_id
        self.event_type  = event_type
        self.details     = details or {}
        self.event_time  = event_time or datetime.now()
        self.recorded_by = recorded_by

    def validate(self):
        expected_keys = EXPECTED_DETAILS.get(self.event_type, [])
        missing_keys  = [k for k in expected_keys if k not in self.details]
        if missing_keys:
            raise ValueError(
                f"Missing details for '{self.event_type}': "
                f"{', '.join(missing_keys)}"
            )

    def __repr__(self):
        return (f"Event(type={self.event_type}, "
                f"cow={self.cow_id}, time={self.event_time})")