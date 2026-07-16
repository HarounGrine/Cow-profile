from models.passport import CowPassport

from datetime import datetime, date


def days_since_last_event(passport, event_type):
    event = passport.latest_event(event_type)
    if not event or not event.event_time:
        return None
    today = date.today()
    return (today - event.event_time.date()).days


def milk_yield_trend(passport):
    milk_events = passport.get_events_by_type("milk_production")
    if len(milk_events) < 2:
        return None
    yields = [e.details.get("liters", 0) for e in milk_events]
    last   = yields[-1]
    prev   = yields[-2]
    if prev == 0:
        return None
    return ((last - prev) / prev) * 100


def estimate_cost_of_inaction(issue_type):
    costs = {
        "fever":            "$800 — estimated lost production + treatment delay",
        "sick":             "$500 — estimated lost production over 2 months",
        "no_health_check":  "$200 — undetected issues may escalate",
        "high_scc":         "$350 — milk rejection risk + mastitis treatment",
        "elevated_scc":     "$150 — reduced milk grade and yield",
        "calving_soon":     "$300 — complications risk if unprepared",
        "milk_decline":     "$200 — revenue loss if feed issue unaddressed",
        "no_weight":        "$100 — unable to track growth or detect issues",
        "high_vet_cost":    "$0 — financial review recommended",
    }
    return costs.get(issue_type, "$100 — estimated impact")


def generate_daily_checklist(passport):
    actions = []

    # ── 🔴 Critical health checks ─────────────────────────────────────────────
    temperature = passport.current_temperature()
    if temperature is not None and temperature > 39.5:
        actions.append({
            "priority":          "🔴",
            "category":          "Health",
            "action":            f"Fever detected ({temperature}°C) — isolate and treat immediately",
            "cost_of_inaction":  estimate_cost_of_inaction("fever"),
        })

    health = passport.current_health()
    if health and health.get("status") == "sick":
        actions.append({
            "priority":         "🔴",
            "category":         "Health",
            "action":           "Cow marked as sick — administer treatment today",
            "cost_of_inaction": estimate_cost_of_inaction("sick"),
        })

    days_health = days_since_last_event(passport, "health_update")
    if days_health is None or days_health > 7:
        actions.append({
            "priority":         "🔴",
            "category":         "Health",
            "action":           f"No health check in {days_health or 'unknown'} days — perform checkup today",
            "cost_of_inaction": estimate_cost_of_inaction("no_health_check"),
        })

    # ── 🔴 Weight tracking ────────────────────────────────────────────────────
    days_weight = days_since_last_event(passport, "weight_update")
    if days_weight is None or days_weight > 30:
        actions.append({
            "priority":         "🔴",
            "category":         "Nutrition",
            "action":           f"No weight recorded in {days_weight or 'unknown'} days — weigh today",
            "cost_of_inaction": estimate_cost_of_inaction("no_weight"),
        })

    # ── 🟡 Milk quality ───────────────────────────────────────────────────────
    milk = passport.current_milk()
    if milk:
        scc = milk.get("scc")
        if scc is not None and scc > 400:
            actions.append({
                "priority":         "🔴",
                "category":         "Milk Quality",
                "action":           f"SCC critically high ({scc:.0f}) — milk rejected, check for mastitis",
                "cost_of_inaction": estimate_cost_of_inaction("high_scc"),
            })
        elif scc is not None and scc > 200:
            actions.append({
                "priority":         "🟡",
                "category":         "Milk Quality",
                "action":           f"SCC elevated ({scc:.0f}) — monitor udder health closely",
                "cost_of_inaction": estimate_cost_of_inaction("elevated_scc"),
            })

    # ── 🟡 Milk yield trend ───────────────────────────────────────────────────
    trend = milk_yield_trend(passport)
    if trend is not None and trend < -15:
        actions.append({
            "priority":         "🟡",
            "category":         "Nutrition",
            "action":           f"Milk yield dropped {abs(trend):.1f}% — review feed ration",
            "cost_of_inaction": estimate_cost_of_inaction("milk_decline"),
        })

    # ── 🟡 Calving alert ──────────────────────────────────────────────────────
    calving_date = passport.expected_calving_date()
    if calving_date:
        today = date.today()
        if isinstance(calving_date, str):
            calving_date = date.fromisoformat(calving_date)
        days_to_calving = (calving_date - today).days
        if 0 <= days_to_calving <= 14:
            actions.append({
                "priority":         "🟡",
                "category":         "Reproduction",
                "action":           f"Calving expected in {days_to_calving} days — prepare calving pen",
                "cost_of_inaction": estimate_cost_of_inaction("calving_soon"),
            })

    # ── 🟡 Financial alert ────────────────────────────────────────────────────
    total_vet = passport.total_vet_cost()
    purchase  = passport.cow.purchase_price
    if purchase > 0 and total_vet > purchase * 0.3:
        actions.append({
            "priority":         "🟡",
            "category":         "Financial",
            "action":           f"Vet costs (${total_vet:.0f}) exceed 30% of purchase price — review treatment plan",
            "cost_of_inaction": estimate_cost_of_inaction("high_vet_cost"),
        })

    # ── 🟢 All clear ──────────────────────────────────────────────────────────
    if not actions:
        actions.append({
            "priority":         "🟢",
            "category":         "General",
            "action":           "No immediate actions required — cow performing normally",
            "cost_of_inaction": None,
        })

    return actions