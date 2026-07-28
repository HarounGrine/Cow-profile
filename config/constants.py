BREED_DATA = { 
    "Holstein":     {"type": "dairy", "growth_mult": 1.0,  "milk_volume_mult": 1.25, "milk_fat_mult": 0.85, "disease_resist": 1.0},
    "Jersey":       {"type": "dairy", "growth_mult": 0.85, "milk_volume_mult": 0.80, "milk_fat_mult": 1.35, "disease_resist": 1.0},
    "Guernsey":     {"type": "dairy", "growth_mult": 0.88, "milk_volume_mult": 0.90, "milk_fat_mult": 1.20, "disease_resist": 1.0},
    "Brown Swiss":  {"type": "dairy", "growth_mult": 0.95, "milk_volume_mult": 1.05, "milk_fat_mult": 1.05, "disease_resist": 1.05},
    "Angus":        {"type": "beef",  "growth_mult": 1.15, "milk_volume_mult": None, "milk_fat_mult": None, "disease_resist": 1.1},
    "Hereford":     {"type": "beef",  "growth_mult": 0.95, "milk_volume_mult": None, "milk_fat_mult": None, "disease_resist": 1.25},
    "Simmental":    {"type": "beef",  "growth_mult": 1.10, "milk_volume_mult": None, "milk_fat_mult": None, "disease_resist": 1.0},
    "Charolais":    {"type": "beef",  "growth_mult": 1.20, "milk_volume_mult": None, "milk_fat_mult": None, "disease_resist": 0.95},
}

EVENT_TYPES = [
    "weight_update",
    "milk_production",
    "health_update",
    "pregnancy_update",
    "location_update",
    "treatment",
    "vaccination",
]

STATUSES = ["active", "inactive", "sold", "deceased"]
COLORS = ["black", "white", "brown", "red", "spotted", "gray","black-white"]
HORN_STATUSES = ["horned", "polled"]
SEXES = ["male", "female"]

COUNTRY_CODES = {
    "Tunisia":        "788",
    "Algeria":        "012",
    "Morocco":        "504",
    "Egypt":          "818",
    "Libya":          "434",
    "France":         "250",
    "Germany":        "276",
    "Italy":          "380",
    "Spain":          "724",
    "United Kingdom": "826",
    "United States":  "840",
    "Canada":         "124",
}