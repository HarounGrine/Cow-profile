import sys
from pathlib import Path
import os

ROOT = Path(__file__).resolve().parent.parent

print("CURRENT DIRECTORY:", os.getcwd())
print("APP LOCATION:", Path(__file__).resolve())
print("ROOT:", ROOT)
print("ROOT CONTENTS:", os.listdir(ROOT))

sys.path.insert(0, str(ROOT))

print("PYTHON PATH:")
for p in sys.path:
    print(p)

import streamlit as st
from datetime import datetime
import pandas as pd

from models.cow import Cow
from models.passport import CowPassport
from simulation.simulator import simulate_days
from decisions.engine import generate_daily_checklist

# ── Page config ────────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="Smart Cow Passport",
    page_icon="🐄",
    layout="wide"
)

# ── Header ─────────────────────────────────────────────────────────────────────
st.markdown("""
    <div style='background-color:#1a472a; padding:16px; border-radius:10px; margin-bottom:20px'>
        <h1 style='color:white; margin:0'>🐄 Smart Cow Passport</h1>
        <p style='color:#a8d5a2; margin:0'>Agricultural Performance Intelligence — Tunisia</p>
    </div>
""", unsafe_allow_html=True)

# ── Build cow and passport ─────────────────────────────────────────────────────
cow = Cow(
    cow_id=1,
    breed="Holstein",
    sex="female",
    date_of_birth=datetime(2020, 5, 15).date(),
    color="black",
    horn_status="polled",
    purchase_price=1500.0,
    purchase_date=datetime(2020, 6, 1).date(),
)

cow_passport = CowPassport(cow)
simulate_days(cow_passport, days=365)

current_status = cow_passport.current_status()
checklist      = generate_daily_checklist(cow_passport)
milk_data      = cow_passport.lifetime_milk_data()
summary        = cow_passport.summary()

# ── Three column layout ────────────────────────────────────────────────────────
col_info, col_status, col_reco = st.columns([1, 1, 1])

# ── Column 1: Cow Identity ─────────────────────────────────────────────────────
with col_info:
    st.markdown("""
        <div style='background-color:#f0f7f0; padding:14px; border-radius:10px;
                    border-left:4px solid #1a472a; height:100%'>
            <h3 style='color:#1a472a; margin-top:0'>🏷️ Cow Identity</h3>
        </div>
    """, unsafe_allow_html=True)

    st.markdown(f"**ISO Tag**")
    st.code(cow.iso_tag, language=None)

    info_data = {
        "Field": ["Breed", "Sex", "Color", "Horn Status",
                  "Date of Birth", "Age", "Purchase Date", "Purchase Price"],
        "Value": [
            cow.breed,
            cow.sex.capitalize(),
            cow.color.capitalize(),
            cow.horn_status.capitalize(),
            str(cow.date_of_birth),
            f"{cow.age_in_years} yrs ({cow.age_in_months} months)",
            str(cow.purchase_date),
            f"${cow.purchase_price:,.2f}",
        ]
    }
    st.dataframe(
        pd.DataFrame(info_data),
        hide_index=True,
        use_container_width=True
    )

# ── Column 2: Current Status ───────────────────────────────────────────────────
with col_status:
    st.markdown("""
        <div style='background-color:#f0f7f0; padding:14px; border-radius:10px;
                    border-left:4px solid #2196F3; height:100%'>
            <h3 style='color:#2196F3; margin-top:0'>📊 Current Status</h3>
        </div>
    """, unsafe_allow_html=True)

    # Weight
    weight = current_status.get("weight_kg")
    st.metric("⚖️ Weight", f"{weight} kg" if weight else "N/A")

    # Temperature
    temp = current_status.get("temperature")
    temp_color = "🔴" if temp and temp > 39.5 else "🟢"
    st.metric("🌡️ Temperature", f"{temp_color} {temp}°C" if temp else "N/A")

    # Health
    health = current_status.get("health")
    if health:
        status_color = "🔴" if health.get("status") == "sick" else "🟢"
        st.metric("🏥 Health Status", f"{status_color} {health.get('status', 'N/A').capitalize()}")
        if health.get("notes"):
            st.caption(f"Notes: {health['notes']}")
    else:
        st.metric("🏥 Health Status", "N/A")

    # Milk
    milk = current_status.get("milk")
    if milk:
        st.metric("🥛 Milk Yield",    f"{milk['liters']} L/day")
        st.metric("🧪 Fat %",         f"{milk['fat_pct']}%")
        st.metric("🧬 Protein %",     f"{milk['protein_pct']}%")
        scc = milk.get("scc")
        scc_color = "🔴" if scc and scc > 400 else ("🟡" if scc and scc > 200 else "🟢")
        st.metric("🔬 SCC",           f"{scc_color} {scc}")
    else:
        st.metric("🥛 Milk",          "N/A")

    # Pregnancy
    pregnant = current_status.get("is_pregnant")
    st.metric("🤰 Pregnancy",
              "✅ Pregnant" if pregnant else "❌ Not Pregnant")

    calving = current_status.get("calving_date")
    if calving:
        st.metric("📅 Expected Calving", str(calving))

    # Location
    location = current_status.get("location")
    st.metric("📍 Location", location or "N/A")

    # Financials
    st.divider()
    total_vet = cow_passport.total_vet_cost()
    st.metric("💊 Total Vet Cost",  f"${total_vet:,.2f}")
    st.metric("🐄 Purchase Price",  f"${cow.purchase_price:,.2f}")

# ── Column 3: Daily Recommendations ───────────────────────────────────────────
with col_reco:
    st.markdown("""
        <div style='background-color:#f0f7f0; padding:14px; border-radius:10px;
                    border-left:4px solid #ff6b35; height:100%'>
            <h3 style='color:#ff6b35; margin-top:0'>📋 Daily Checklist</h3>
        </div>
    """, unsafe_allow_html=True)

    if not checklist:
        st.success("✅ No actions required today")
    else:
        for item in checklist:
            priority = item["priority"]
            if priority == "🔴":
                st.error(f"**{item['category']}** — {item['action']}")
            elif priority == "🟡":
                st.warning(f"**{item['category']}** — {item['action']}")
            else:
                st.success(f"**{item['category']}** — {item['action']}")

            if item.get("cost_of_inaction"):
                st.caption(f"💰 Cost of inaction: {item['cost_of_inaction']}")

    # Lifetime milk summary
    st.divider()
    st.markdown("**🥛 Lifetime Milk Summary**")
    m1, m2 = st.columns(2)
    m1.metric("Total Liters",  f"{milk_data['total_liters']:,.0f} L")
    m2.metric("Avg SCC",       f"{milk_data['avg_scc']:,.0f}")
    m3, m4 = st.columns(2)
    m3.metric("Avg Fat %",     f"{milk_data['avg_fat_pct']:.2f}%")
    m4.metric("Avg Protein %", f"{milk_data['avg_protein_pct']:.2f}%")

# ── Recent Events Table ────────────────────────────────────────────────────────
st.divider()
st.markdown("### 📅 Recent Events")

events = []
for event in cow_passport.get_events():
    row = {
        "Date":       event.event_time.strftime("%Y-%m-%d %H:%M"),
        "Type":       event.event_type.replace("_", " ").title(),
        "Recorded By": event.recorded_by,
    }
    row.update({
        k: v for k, v in event.details.items()
        if isinstance(v, (str, int, float, bool))
    })
    events.append(row)

if events:
    df = pd.DataFrame(events)
    st.dataframe(df, use_container_width=True, hide_index=True)
else:
    st.info("No events recorded yet.")