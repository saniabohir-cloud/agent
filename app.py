"""Agent 2 — Farm Operations Manager (separate Streamlit app).

Manages physical operations of all farms: Land, Crops, Livestock, Labour,
Machinery, Inventory, Irrigation, Production.
Demo data is fake. Records are session-only (no database; refresh clears adds).
Not a doctor/vet replacement — health concerns are flagged for human review.
"""
try:
    import streamlit as st
except ImportError:  # allows logic tests without Streamlit installed
    st = None

DEPARTMENTS = {
    "Land": "Fields, acreage, GPS, soil",
    "Crops": "Sowing, irrigation, spraying, harvesting",
    "Livestock": "Animals, feed, milk, breeding, health records",
    "Labour": "Attendance, assignments, work completion",
    "Machinery": "Fuel, usage, repair schedules",
    "Inventory": "Stock, issue, receipt and transfers",
    "Irrigation": "Water schedules and pump records",
    "Production": "Crop yields and livestock production",
}

AUTONOMOUS_ACTIONS = [
    "Create daily field activity schedules",
    "Record crop inspections",
    "Calculate stock requirements",
    "Monitor inventory levels",
    "Schedule routine maintenance",
    "Track livestock feeding",
    "Generate daily operational reports",
    "Flag crop disease or animal health concerns for human review",
]

RESTRICTIONS = [
    "Cannot independently approve major purchases",
    "Cannot change approved financial budgets",
    "Cannot dispose of significant assets",
    "Cannot authorize veterinary treatments requiring professional judgment",
]

# ---- Fake demo data (not real farms/people) ----
FAKE_LAND = [
    {"Farm": "Multan Farm (fake)", "Field": "Field A", "Acres": 5, "GPS": "30.1, 71.4", "Soil": "Loam"},
    {"Farm": "Sahiwal Farm (fake)", "Field": "Field B", "Acres": 8, "GPS": "30.7, 73.1", "Soil": "Clay loam"},
    {"Farm": "Faisalabad Farm (fake)", "Field": "Field C", "Acres": 6, "GPS": "31.4, 73.1", "Soil": "Sandy loam"},
]
FAKE_CROPS = [
    {"Farm": "Multan Farm (fake)", "Crop": "Wheat", "Stage": "Irrigation", "Health note": "Yellow leaves in corner", "Next action": "Inspect today"},
    {"Farm": "Sahiwal Farm (fake)", "Crop": "Maize", "Stage": "Sowing", "Health note": "Normal", "Next action": "Sow remaining 2 acres"},
    {"Farm": "Faisalabad Farm (fake)", "Crop": "Cotton", "Stage": "Spraying", "Health note": "Whitefly seen", "Next action": "Human review before spray"},
]
FAKE_LIVESTOCK = [
    {"Animal ID": "COW-01", "Type": "Cow", "Feed kg/day": 18, "Milk L/day": 12, "Breeding": "Pregnant", "Health note": "Normal"},
    {"Animal ID": "COW-02", "Type": "Cow", "Feed kg/day": 16, "Milk L/day": 6, "Breeding": "Open", "Health note": "Low milk, eating less"},
    {"Animal ID": "BUF-01", "Type": "Buffalo", "Feed kg/day": 20, "Milk L/day": 9, "Breeding": "Pregnant", "Health note": "Vaccination due"},
]
FAKE_LABOUR = [
    {"Worker": "Worker A (fake)", "Attendance": "Present", "Assignment": "Irrigation Field A", "Work done %": 80},
    {"Worker": "Worker B (fake)", "Attendance": "Present", "Assignment": "Feed livestock", "Work done %": 100},
    {"Worker": "Worker C (fake)", "Attendance": "Absent", "Assignment": "Spray check", "Work done %": 0},
]
FAKE_MACHINERY = [
    {"Machine": "Tractor 1 (fake)", "Fuel L": 40, "Usage hours": 1200, "Next repair": "Oil change due"},
    {"Machine": "Pump 1 (fake)", "Fuel L": 15, "Usage hours": 640, "Next repair": "Check belt this week"},
    {"Machine": "Sprayer 1 (fake)", "Fuel L": 8, "Usage hours": 210, "Next repair": "OK"},
]
FAKE_INVENTORY = [
    {"Item": "Wheat seed", "Stock": 500, "Unit": "kg", "Minimum": 200, "Warehouse": "Store 1"},
    {"Item": "Urea fertilizer", "Stock": 12, "Unit": "bags", "Minimum": 20, "Warehouse": "Store 1"},
    {"Item": "Animal feed", "Stock": 900, "Unit": "kg", "Minimum": 500, "Warehouse": "Store 2"},
    {"Item": "Diesel", "Stock": 60, "Unit": "L", "Minimum": 100, "Warehouse": "Store 1"},
    {"Item": "Medicine (vet)", "Stock": 10, "Unit": "packs", "Minimum": 5, "Warehouse": "Store 2"},
]
FAKE_IRRIGATION = [
    {"Farm": "Multan Farm (fake)", "Field": "Field A", "Water time": "06:00-09:00", "Pump": "Pump 1", "Status": "Scheduled"},
    {"Farm": "Sahiwal Farm (fake)", "Field": "Field B", "Water time": "10:00-12:00", "Pump": "Pump 2", "Status": "Scheduled"},
    {"Farm": "Faisalabad Farm (fake)", "Field": "Field C", "Water time": "Tomorrow 06:00", "Pump": "Pump 1", "Status": "Waiting"},
]
FAKE_PRODUCTION = [
    {"Farm": "Multan Farm (fake)", "Item": "Wheat yield", "Quantity": 2000, "Unit": "kg", "Acres": 2},
    {"Farm": "Sahiwal Farm (fake)", "Item": "Maize yield", "Quantity": 2400, "Unit": "kg", "Acres": 3},
    {"Farm": "All farms (fake)", "Item": "Milk today", "Quantity": 27, "Unit": "L", "Acres": 0},
]


# ---- Logic (testable without Streamlit) ----
def low_stock_flags(inventory):
    return [f"LOW STOCK: {r['Item']} {r['Stock']} {r['Unit']} (minimum {r['Minimum']}) — human approval needed to buy"
            for r in inventory if r["Stock"] < r["Minimum"]]


def health_flags(crops, livestock):
    flags = []
    for c in crops:
        note = c["Health note"].lower()
        if note != "normal":
            flags.append(f"CROP FLAG: {c['Crop']} at {c['Farm']} — {c['Health note']} — human review before spray")
    for a in livestock:
        note = a["Health note"].lower()
        if note != "normal":
            flags.append(f"ANIMAL FLAG: {a['Animal ID']} — {a['Health note']} — human/vet review, agent cannot authorize treatment")
    return flags


def maintenance_flags(machinery):
    return [f"MAINTENANCE: {m['Machine']} — {m['Next repair']}"
            for m in machinery if "due" in m["Next repair"].lower() or "check" in m["Next repair"].lower()]


def all_flags(crops=FAKE_CROPS, livestock=FAKE_LIVESTOCK, inventory=FAKE_INVENTORY, machinery=FAKE_MACHINERY):
    return health_flags(crops, livestock) + low_stock_flags(inventory) + maintenance_flags(machinery)


def daily_schedule(crops=FAKE_CROPS, irrigation=FAKE_IRRIGATION, labour=FAKE_LABOUR):
    schedule = []
    for i in irrigation:
        if i["Status"] == "Scheduled":
            schedule.append(f"{i['Water time']} — Irrigation {i['Field']} ({i['Farm']}), {i['Pump']}")
    for c in crops:
        schedule.append(f"Inspect {c['Crop']} ({c['Farm']}) — {c['Next action']}")
    schedule.append("Feed livestock and record milk")
    for w in labour:
        if w["Attendance"] == "Present" and w["Work done %"] < 100:
            schedule.append(f"{w['Worker']}: finish {w['Assignment']} ({w['Work done %']}% done)")
    return schedule


def yield_per_acre(quantity, acres):
    return round(quantity / acres, 2) if acres else 0


def daily_report(land=FAKE_LAND, crops=FAKE_CROPS, livestock=FAKE_LIVESTOCK,
                 labour=FAKE_LABOUR, inventory=FAKE_INVENTORY, production=FAKE_PRODUCTION):
    present = sum(1 for w in labour if w["Attendance"] == "Present")
    milk = sum(a["Milk L/day"] for a in livestock)
    feed = sum(a["Feed kg/day"] for a in livestock)
    return {
        "farms": len({r["Farm"] for r in land}),
        "total_acres": sum(r["Acres"] for r in land),
        "crops_active": len(crops),
        "animals": len(livestock),
        "milk_litres_today": milk,
        "feed_kg_today": feed,
        "workers_present": f"{present}/{len(labour)}",
        "low_stock_items": len(low_stock_flags(inventory)),
        "flags": len(all_flags()),
        "production_rows": len(production),
    }


def stock_requirement(daily_use, days):
    """Calculate stock requirement for a number of days."""
    return daily_use * days


# ---- UI ----
def main():
    st.set_page_config(page_title="Agent 2 — Farm Operations", page_icon="🚜", layout="wide")
    st.title("🚜 Agent 2 — Farm Operations Manager")
    st.caption("Physical operations of all farms. Demo data is fake. Records are session-only. "
               "Health flags go to human review — this agent is not a doctor/vet replacement.")

    report = daily_report()
    c1, c2, c3, c4, c5 = st.columns(5)
    c1.metric("Farms", report["farms"])
    c2.metric("Total acres", report["total_acres"])
    c3.metric("Animals", report["animals"])
    c4.metric("Milk today (L)", report["milk_litres_today"])
    c5.metric("Flags for human", report["flags"])

    tabs = st.tabs(["🏠 Departments", "🗺️ Land", "🌱 Crops", "🐄 Livestock", "👷 Labour",
                    "🚜 Machinery", "📦 Inventory", "💧 Irrigation", "📈 Production",
                    "🗓️ Daily Schedule & Report", "⛔ Restrictions"])

    with tabs[0]:
        st.subheader("Departments Agent 2 manages")
        st.table([{"Department": k, "Agent 2 functions": v} for k, v in DEPARTMENTS.items()])
        st.subheader("Autonomous actions (agent can do alone)")
        for a in AUTONOMOUS_ACTIONS:
            st.write(f"✅ {a}")

    with tabs[1]:
        st.subheader("Land — fields, acreage, GPS, soil")
        st.dataframe(FAKE_LAND, use_container_width=True)
    with tabs[2]:
        st.subheader("Crops — sowing, irrigation, spraying, harvesting")
        st.dataframe(FAKE_CROPS, use_container_width=True)
        st.info("Crop inspection recorded. Disease notes are flagged for human review before any spray.")
    with tabs[3]:
        st.subheader("Livestock — animals, feed, milk, breeding, health")
        st.dataframe(FAKE_LIVESTOCK, use_container_width=True)
        st.write(f"Total feed today: **{report['feed_kg_today']} kg** · Total milk today: **{report['milk_litres_today']} L**")
    with tabs[4]:
        st.subheader("Labour — attendance, assignments, work completion")
        st.dataframe(FAKE_LABOUR, use_container_width=True)
        st.write(f"Workers present: **{report['workers_present']}**")
    with tabs[5]:
        st.subheader("Machinery — fuel, usage, repair schedules")
        st.dataframe(FAKE_MACHINERY, use_container_width=True)
        for f in maintenance_flags(FAKE_MACHINERY):
            st.warning(f)
    with tabs[6]:
        st.subheader("Inventory — stock, issue, receipt, transfers")
        st.dataframe(FAKE_INVENTORY, use_container_width=True)
        for f in low_stock_flags(FAKE_INVENTORY):
            st.warning(f)
        st.write("**Stock requirement calculator**")
        daily = st.number_input("Daily use", min_value=0.0, value=50.0)
        days = st.number_input("Days", min_value=0, value=7)
        st.write(f"Requirement: **{stock_requirement(daily, days)}** units for {days} days")
    with tabs[7]:
        st.subheader("Irrigation — water schedules and pump records")
        st.dataframe(FAKE_IRRIGATION, use_container_width=True)
    with tabs[8]:
        st.subheader("Production — crop yields and livestock production")
        rows = [{**r, "Yield/acre": yield_per_acre(r["Quantity"], r["Acres"])} for r in FAKE_PRODUCTION]
        st.dataframe(rows, use_container_width=True)
    with tabs[9]:
        st.subheader("Daily field activity schedule (auto-created)")
        for i, item in enumerate(daily_schedule(), 1):
            st.write(f"{i}. {item}")
        st.subheader("Daily operational report (auto-generated)")
        st.json(report)
        st.subheader("🚩 Flags for human review")
        flags = all_flags()
        if flags:
            for f in flags:
                st.error(f)
        else:
            st.success("No flags today.")
    with tabs[10]:
        st.subheader("⛔ Restrictions — Agent 2 cannot do these alone")
        for r in RESTRICTIONS:
            st.error(r)
        st.info("Major purchases, budget changes, asset disposal and veterinary treatment decisions "
                "always need human approval.")


if __name__ == "__main__" and st is not None:
    main()
