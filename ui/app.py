# =============================================================================
# IMPORT PATH
# =============================================================================

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))


# =============================================================================
# IMPORTS
# =============================================================================

import streamlit as st
import pandas as pd

from database.database import SessionLocal
from database.tables import Farm, Herd, Cow as CowDB, Event

from models.cow import Cow
from models.passport import CowPassport

from simulation.simulator import simulate_days
from decisions.engine import generate_daily_checklist


# =============================================================================
# PAGE CONFIG
# =============================================================================

st.set_page_config(
    page_title="Smart Cow Passport",
    page_icon="🐄",
    layout="wide"
)


# =============================================================================
# DATABASE
# =============================================================================

db = SessionLocal()


# =============================================================================
# HEADER
# =============================================================================

st.markdown(
    """
    <div style="
        background-color:#1a472a;
        padding:24px;
        border-radius:12px;
        margin-bottom:20px
    ">
        <h1 style="color:white; margin:0">
            🐄 Smart Cow Passport
        </h1>

        <p style="color:#a8d5a2; margin:5px 0 0 0; font-size:18px">
            Agricultural Performance Intelligence — Tunisia
        </p>

        <p style="color:#d5ead2; margin:8px 0 0 0">
            Farm-level livestock monitoring, simulation and decision intelligence
        </p>
    </div>
    """,
    unsafe_allow_html=True
)


# =============================================================================
# LOAD FARMS
# =============================================================================

farms = db.query(Farm).all()

if not farms:
    st.warning(
        "No farms found in the database. "
        "Please run: python -m database.seed"
    )
    db.close()
    st.stop()


# =============================================================================
# FARM SELECTION
# =============================================================================

st.markdown("## 🏡 Farm Overview")

farm_options = {
    f"{farm.name} — {farm.city}, {farm.country}": farm.id
    for farm in farms
}

selected_farm_name = st.selectbox(
    "Select a farm",
    options=list(farm_options.keys())
)

selected_farm_id = farm_options[selected_farm_name]

selected_farm = (
    db.query(Farm)
    .filter(Farm.id == selected_farm_id)
    .first()
)


# =============================================================================
# LOAD HERDS
# =============================================================================

herds = (
    db.query(Herd)
    .filter(Herd.farm_id == selected_farm.id)
    .all()
)

herd_ids = [herd.id for herd in herds]


# =============================================================================
# LOAD COWS
# =============================================================================

if herd_ids:

    cows = (
        db.query(CowDB)
        .filter(CowDB.herd_id.in_(herd_ids))
        .all()
    )

else:

    cows = []


# =============================================================================
# FARM KPI CARDS
# =============================================================================

farm_col1, farm_col2, farm_col3, farm_col4 = st.columns(4)

farm_col1.metric(
    "🏡 Farm",
    selected_farm.name
)

farm_col2.metric(
    "🐂 Herds",
    len(herds)
)

farm_col3.metric(
    "🐄 Total Cows",
    len(cows)
)

farm_col4.metric(
    "📍 Location",
    selected_farm.city
)


# =============================================================================
# HERD COMPOSITION
# =============================================================================

st.markdown("### 🐂 Herd Composition")

herd_data = []

for herd in herds:

    herd_cows = [
        cow for cow in cows
        if cow.herd_id == herd.id
    ]

    herd_data.append(
        {
            "Herd": herd.name,
            "Purpose": herd.purpose,
            "Number of Cows": len(herd_cows)
        }
    )


if herd_data:

    st.dataframe(
        pd.DataFrame(herd_data),
        hide_index=True,
        use_container_width=True
    )

else:

    st.info("No herds found for this farm.")


# =============================================================================
# COW SELECTION
# =============================================================================

st.divider()

st.markdown("## 🐄 Animal Passport")


if not cows:

    st.warning("No cows found for this farm.")
    db.close()
    st.stop()


cow_options = {
    (
        f"{cow.iso_tag} — "
        f"{cow.breed} — "
        f"{cow.sex.capitalize()}"
    ): cow.id

    for cow in cows
}


selected_cow_name = st.selectbox(
    "Select a cow to inspect",
    options=list(cow_options.keys())
)


selected_cow_id = cow_options[selected_cow_name]


selected_cow_db = (
    db.query(CowDB)
    .filter(CowDB.id == selected_cow_id)
    .first()
)


# =============================================================================
# FIND HERD OF SELECTED COW
# =============================================================================

selected_herd = (
    db.query(Herd)
    .filter(Herd.id == selected_cow_db.herd_id)
    .first()
)


# =============================================================================
# CONVERT DATABASE COW TO DOMAIN COW
# =============================================================================

cow = Cow(
    cow_id=selected_cow_db.id,
    iso_tag=selected_cow_db.iso_tag,
    breed=selected_cow_db.breed,
    sex=selected_cow_db.sex,
    date_of_birth=selected_cow_db.birth_date,
    
    color=selected_cow_db.color,
    horn_status=selected_cow_db.horn_status,
    purchase_price=float(selected_cow_db.purchase_price),
    purchase_date=selected_cow_db.purchase_date,
)


# =============================================================================
# SIMULATION
# =============================================================================

cow_passport = CowPassport(cow)

simulate_days(
    cow_passport,
    days=365
)


# =============================================================================
# COMPUTED DATA
# =============================================================================

current_status = cow_passport.current_status()

checklist = generate_daily_checklist(
    cow_passport
)

milk_data = cow_passport.lifetime_milk_data()

summary = cow_passport.summary()


# =============================================================================
# DATABASE CONTEXT
# =============================================================================

context_col1, context_col2, context_col3 = st.columns(3)


with context_col1:

    st.markdown(
        f"""
        **🏡 Farm**

        {selected_farm.name}
        """
    )


with context_col2:

    st.markdown(
        f"""
        **🐂 Herd**

        {selected_herd.name}
        """
    )


with context_col3:

    st.markdown(
        f"""
        **🎯 Purpose**

        {selected_herd.purpose}
        """
    )


# =============================================================================
# THREE-COLUMN PASSPORT LAYOUT
# =============================================================================

col_info, col_status, col_reco = st.columns(
    [1, 1, 1]
)


# =============================================================================
# COLUMN 1 — COW IDENTITY
# =============================================================================

with col_info:

    st.markdown(
        """
        <div style="
            background-color:#f0f7f0;
            padding:14px;
            border-radius:10px;
            border-left:4px solid #1a472a
        ">
            <h3 style="color:#1a472a; margin-top:0">
                🏷️ Cow Identity
            </h3>
        </div>
        """,
        unsafe_allow_html=True
    )


    st.markdown("**ISO Tag**")

    st.code(
        cow.iso_tag,
        language=None
    )


    info_data = {

        "Field": [

            "Farm",
            "Herd",
            "Breed",
            "Sex",
            "Color",
            "Horn Status",
            "Date of Birth",
            "Age",
            "Purchase Date",
            "Purchase Price",

        ],

        "Value": [

            selected_farm.name,

            selected_herd.name,

            cow.breed,

            cow.sex.capitalize(),

            cow.color.capitalize(),

            cow.horn_status.capitalize(),

            str(cow.date_of_birth),

            (
                f"{cow.age_in_years} yrs "
                f"({cow.age_in_months} months)"
            ),

            str(cow.purchase_date),

            f"€{cow.purchase_price:,.2f}",

        ]

    }


    st.dataframe(
        pd.DataFrame(info_data),
        hide_index=True,
        use_container_width=True
    )


# =============================================================================
# COLUMN 2 — CURRENT STATUS
# =============================================================================

with col_status:

    st.markdown(
        """
        <div style="
            background-color:#f0f7f0;
            padding:14px;
            border-radius:10px;
            border-left:4px solid #2196F3
        ">
            <h3 style="color:#2196F3; margin-top:0">
                📊 Current Status
            </h3>
        </div>
        """,
        unsafe_allow_html=True
    )


    # -------------------------------------------------------------------------
    # WEIGHT
    # -------------------------------------------------------------------------

    weight = current_status.get(
        "weight_kg"
    )

    st.metric(
        "⚖️ Weight",
        f"{weight} kg"
        if weight
        else "N/A"
    )


    # -------------------------------------------------------------------------
    # TEMPERATURE
    # -------------------------------------------------------------------------

    temp = current_status.get(
        "temperature"
    )


    temp_color = (
        "🔴"
        if temp and temp > 39.5
        else "🟢"
    )


    st.metric(
        "🌡️ Temperature",

        (
            f"{temp_color} {temp}°C"
            if temp
            else "N/A"
        )
    )


    # -------------------------------------------------------------------------
    # HEALTH
    # -------------------------------------------------------------------------

    health = current_status.get(
        "health"
    )


    if health:

        status_color = (
            "🔴"
            if health.get("status") == "sick"
            else "🟢"
        )


        st.metric(
            "🏥 Health Status",

            (
                f"{status_color} "
                f"{health.get('status', 'N/A').capitalize()}"
            )
        )


        if health.get("notes"):

            st.caption(
                f"Notes: {health['notes']}"
            )


    else:

        st.metric(
            "🏥 Health Status",
            "N/A"
        )


    # -------------------------------------------------------------------------
    # MILK
    # -------------------------------------------------------------------------

    milk = current_status.get(
        "milk"
    )


    if milk:

        st.metric(
            "🥛 Milk Yield",
            f"{milk['liters']} L/day"
        )


        st.metric(
            "🧪 Fat %",
            f"{milk['fat_pct']}%"
        )


        st.metric(
            "🧬 Protein %",
            f"{milk['protein_pct']}%"
        )


        scc = milk.get(
            "scc"
        )


        scc_color = (

            "🔴"
            if scc and scc > 400

            else "🟡"
            if scc and scc > 200

            else "🟢"

        )


        st.metric(
            "🔬 SCC",
            f"{scc_color} {scc}"
        )


    else:

        st.metric(
            "🥛 Milk",
            "N/A"
        )


    # -------------------------------------------------------------------------
    # PREGNANCY
    # -------------------------------------------------------------------------

    pregnant = current_status.get(
        "is_pregnant"
    )


    st.metric(
        "🤰 Pregnancy",

        (
            "✅ Pregnant"
            if pregnant
            else "❌ Not Pregnant"
        )
    )


    # -------------------------------------------------------------------------
    # CALVING
    # -------------------------------------------------------------------------

    calving = current_status.get(
        "calving_date"
    )


    if calving:

        st.metric(
            "📅 Expected Calving",
            str(calving)
        )


    # -------------------------------------------------------------------------
    # LOCATION
    # -------------------------------------------------------------------------

    location = current_status.get(
        "location"
    )


    st.metric(
        "📍 Location",
        location or "N/A"
    )


    # -------------------------------------------------------------------------
    # FINANCIALS
    # -------------------------------------------------------------------------

    st.divider()


    total_vet = cow_passport.total_vet_cost()


    st.metric(
        "💊 Total Vet Cost",
        f"€{total_vet:,.2f}"
    )


    st.metric(
        "🐄 Purchase Price",
        f"€{cow.purchase_price:,.2f}"
    )


# =============================================================================
# COLUMN 3 — DAILY RECOMMENDATIONS
# =============================================================================

with col_reco:

    st.markdown(
        """
        <div style="
            background-color:#f0f7f0;
            padding:14px;
            border-radius:10px;
            border-left:4px solid #ff6b35
        ">
            <h3 style="color:#ff6b35; margin-top:0">
                📋 Daily Checklist
            </h3>
        </div>
        """,
        unsafe_allow_html=True
    )


    if not checklist:

        st.success(
            "✅ No actions required today"
        )


    else:

        for item in checklist:

            priority = item["priority"]


            if priority == "🔴":

                st.error(
                    f"**{item['category']}** — "
                    f"{item['action']}"
                )


            elif priority == "🟡":

                st.warning(
                    f"**{item['category']}** — "
                    f"{item['action']}"
                )


            else:

                st.success(
                    f"**{item['category']}** — "
                    f"{item['action']}"
                )


            if item.get(
                "cost_of_inaction"
            ):

                st.caption(
                    "💰 Cost of inaction: "
                    f"{item['cost_of_inaction']}"
                )


    # -------------------------------------------------------------------------
    # LIFETIME MILK SUMMARY
    # -------------------------------------------------------------------------

    st.divider()


    st.markdown(
        "**🥛 Lifetime Milk Summary**"
    )


    m1, m2 = st.columns(2)


    m1.metric(
        "Total Liters",
        f"{milk_data['total_liters']:,.0f} L"
    )


    m2.metric(
        "Avg SCC",
        f"{milk_data['avg_scc']:,.0f}"
    )


    m3, m4 = st.columns(2)


    m3.metric(
        "Avg Fat %",
        f"{milk_data['avg_fat_pct']:.2f}%"
    )


    m4.metric(
        "Avg Protein %",
        f"{milk_data['avg_protein_pct']:.2f}%"
    )


# =============================================================================
# DATABASE EVENT HISTORY
# =============================================================================

st.divider()

st.markdown(
    "### 📅 Database Event History"
)


db_events = (

    db.query(Event)

    .filter(
        Event.cow_id == selected_cow_db.id
    )

    .order_by(
        Event.event_time.desc()
    )

    .all()

)


if db_events:

    event_rows = []


    for event in db_events:

        event_rows.append(

            {

                "Date": event.event_time.strftime(
                    "%Y-%m-%d %H:%M"
                ),

                "Type": event.event_type,

                "Recorded By": event.recorded_by,

                "Description": event.description,

            }

        )


    event_df = pd.DataFrame(
        event_rows
    )


    st.dataframe(
        event_df,
        use_container_width=True,
        hide_index=True
    )


else:

    st.info(
        "No database events recorded for this cow."
    )


# =============================================================================
# DATABASE ARCHITECTURE DISPLAY
# =============================================================================

st.divider()


with st.expander(
    "🗄️ View Database Architecture"
):

    st.markdown(
        """
        ### Current Data Hierarchy

        ```
        🏡 Farm
            │
            ├── 🐂 Herd
            │       │
            │       └── 🐄 Cow
            │               │
            │               ├── 📋 Passport
            │               ├── 📊 Simulation
            │               ├── 🧠 Decision Engine
            │               └── 📅 Events
        ```

        ### Current Data Flow

        ```
        SQLite Database
                │
                ▼
        Farm → Herd → Cow
                │
                ▼
        Domain Cow Model
                │
                ▼
        Simulation Engine
                │
                ▼
        Cow Passport
                │
                ▼
        Decision Engine
                │
                ▼
        Streamlit Dashboard
        ```
        """
    )


# =============================================================================
# CLOSE DATABASE SESSION
# =============================================================================

db.close()