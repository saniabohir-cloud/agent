"""Advanced Farm Agent — Crop + Livestock + Farm Operations (one app).

Easy to use: big buttons, simple English, Roman Urdu toggle, one-click demo.
Dashboard with KPIs, charts, alerts, inventory, labour, machinery,
irrigation, production and profit. Demo data is FAKE. Records added in the
app are session-only (no database; refresh clears them).
Not a doctor/vet replacement — health concerns are flagged for human review.
Agent restrictions: cannot approve major purchases, change approved budgets,
dispose of significant assets, or authorize veterinary treatments.
"""
try:
    import streamlit as st
except ImportError:  # allows logic tests without Streamlit installed
    st = None

# ---------------------------------------------------------------- fake data
FARMS = [
    {"Company": "Green Farms (fake)", "Farm": "Multan Farm", "Field": "Field A",
     "Acres": 5, "GPS": "30.1, 71.4", "Soil": "Loam", "Ownership": "Owned",
     "Manager": "Manager 1 (fake)", "Budget PKR": 800000},
    {"Company": "Green Farms (fake)", "Farm": "Sahiwal Farm", "Field": "Field B",
     "Acres": 8, "GPS": "30.7, 73.1", "Soil": "Clay loam", "Ownership": "Lease",
     "Manager": "Manager 2 (fake)", "Budget PKR": 650000},
    {"Company": "Agri Unit North (fake)", "Farm": "Faisalabad Farm", "Field": "Field C",
     "Acres": 6, "GPS": "31.4, 73.1", "Soil": "Sandy loam", "Ownership": "Lease",
     "Manager": "Manager 3 (fake)", "Budget PKR": 400000},
]
CROPS = [
    {"Farm": "Multan Farm", "Crop": "Wheat", "Stage": "Irrigation", "Acres": 2,
     "Health": "Yellow leaves in corner", "Next": "Check field today"},
    {"Farm": "Sahiwal Farm", "Crop": "Maize", "Stage": "Sowing", "Acres": 3,
     "Health": "Normal", "Next": "Sow last 2 acres"},
    {"Farm": "Faisalabad Farm", "Crop": "Cotton", "Stage": "Spray check", "Acres": 4,
     "Health": "Whitefly seen", "Next": "Human check before spray"},
]
LIVESTOCK = [
    {"ID": "COW-01", "Type": "Cow", "Breed": "Sahiwal", "Age yrs": 5, "Weight kg": 380,
     "Shed": "Shed 1", "Feed kg/day": 18, "Milk L/day": 12, "Breeding": "Pregnant",
     "Health": "Normal", "Vaccine": "Done"},
    {"ID": "COW-02", "Type": "Cow", "Breed": "Cross", "Age yrs": 4, "Weight kg": 340,
     "Shed": "Shed 1", "Feed kg/day": 16, "Milk L/day": 6, "Breeding": "Open",
     "Health": "Low milk, eating less", "Vaccine": "Done"},
    {"ID": "BUF-01", "Type": "Buffalo", "Breed": "Nili-Ravi", "Age yrs": 6, "Weight kg": 520,
     "Shed": "Shed 2", "Feed kg/day": 20, "Milk L/day": 9, "Breeding": "Pregnant",
     "Health": "Vaccination due", "Vaccine": "Due"},
]
INVENTORY = [
    {"Item": "Wheat seed", "Stock": 500, "Unit": "kg", "Minimum": 200,
     "Store": "Store 1", "Batch": "B-101", "Expiry": "2027-06"},
    {"Item": "Urea fertilizer", "Stock": 12, "Unit": "bags", "Minimum": 20,
     "Store": "Store 1", "Batch": "B-102", "Expiry": "2027-03"},
    {"Item": "Animal feed", "Stock": 900, "Unit": "kg", "Minimum": 500,
     "Store": "Store 2", "Batch": "B-103", "Expiry": "2027-02"},
    {"Item": "Diesel", "Stock": 60, "Unit": "L", "Minimum": 100,
     "Store": "Store 1", "Batch": "-", "Expiry": "-"},
    {"Item": "Vet medicine", "Stock": 10, "Unit": "packs", "Minimum": 5,
     "Store": "Store 2", "Batch": "B-104", "Expiry": "2026-12"},
]
LABOUR = [
    {"Worker": "Worker A (fake)", "Today": "Present", "Work": "Water Field A", "Done %": 80},
    {"Worker": "Worker B (fake)", "Today": "Present", "Work": "Feed animals", "Done %": 100},
    {"Worker": "Worker C (fake)", "Today": "Absent", "Work": "Spray check", "Done %": 0},
]
MACHINERY = [
    {"Machine": "Tractor 1 (fake)", "Fuel L": 40, "Hours used": 1200, "Repair": "Oil change due"},
    {"Machine": "Pump 1 (fake)", "Fuel L": 15, "Hours used": 640, "Repair": "Check belt this week"},
    {"Machine": "Sprayer 1 (fake)", "Fuel L": 8, "Hours used": 210, "Repair": "OK"},
]
IRRIGATION = [
    {"Farm": "Multan Farm", "Field": "Field A", "Time": "06:00-09:00", "Pump": "Pump 1",
     "Hours": 3, "Status": "Today"},
    {"Farm": "Sahiwal Farm", "Field": "Field B", "Time": "10:00-12:00", "Pump": "Pump 2",
     "Hours": 2, "Status": "Today"},
    {"Farm": "Faisalabad Farm", "Field": "Field C", "Time": "Tomorrow 06:00", "Pump": "Pump 1",
     "Hours": 3, "Status": "Waiting"},
]
PRODUCTION = [
    {"Farm": "Multan Farm", "Item": "Wheat", "Qty kg": 2000, "Acres": 2,
     "Price PKR/kg": 100, "Cost PKR": 80000},
    {"Farm": "Sahiwal Farm", "Item": "Maize", "Qty kg": 2400, "Acres": 3,
     "Price PKR/kg": 80, "Cost PKR": 90000},
    {"Farm": "Faisalabad Farm", "Item": "Cotton", "Qty kg": 900, "Acres": 4,
     "Price PKR/kg": 220, "Cost PKR": 110000},
]
MILK_7_DAYS = {"Day": ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Today"],
               "Milk L": [24, 25, 23, 26, 25, 26, 27]}
MONTHS = {"Month": ["Sep", "Oct", "Nov", "Dec"],
          "Income PKR": [180000, 210000, 240000, 268000],
          "Cost PKR": [150000, 160000, 175000, 185000]}

RESTRICTIONS_EN = [
    "Agent cannot approve big purchases alone.",
    "Agent cannot change approved budget.",
    "Agent cannot sell big farm assets.",
    "Agent cannot decide animal medicine. Vet must decide.",
]
RESTRICTIONS_UR = [
    "Agent akela bari khareedari approve nahi kar sakta.",
    "Agent approved budget change nahi kar sakta.",
    "Agent bari farm cheezain nahi bech sakta.",
    "Agent janwar ki dawa decide nahi kar sakta. Doctor (vet) decide karega.",
]

# ------------------------------------------------------------- simple words
T = {
    "title": ("🌾 Advanced Farm Agent", "🌾 Advanced Farm Agent"),
    "sub": ("Crop + Animals + All Farm Work. One easy app. Demo data is fake.",
            "Fasal + Janwar + Sara Farm Kaam. Ek asan app. Demo data fake hai."),
    "demo": ("▶  ONE-CLICK DEMO", "▶  EK CLICK DEMO"),
    "next": ("Next ▶", "Agla ▶"),
    "finish": ("✔ Finish Demo", "✔ Demo Khatam"),
    "dashboard": ("🏠 Dashboard", "🏠 Dashboard"),
    "crops": ("🌱 Crops", "🌱 Fasal"),
    "animals": ("🐄 Animals", "🐄 Janwar"),
    "stock": ("📦 Stock", "📦 Stock / Saman"),
    "labour": ("👷 Workers", "👷 Mazdoor"),
    "machines": ("🚜 Machines", "🚜 Machine"),
    "water": ("💧 Water", "💧 Pani"),
    "profit": ("💰 Profit", "💰 Munafa"),
    "alerts": ("🚩 Alerts & Advice", "🚩 Alert aur Mashwara"),
    "farms": ("🗺️ Farms", "🗺️ Farm"),
    "today": ("Today at a glance", "Aaj ki halat"),
    "alerts_today": ("🚩 Problems today — human check needed",
                     "🚩 Aaj ke maslay — insan check kare"),
    "schedule": ("🕐 Today's work plan", "🕐 Aaj ka kaam plan"),
    "add": ("➕ Add", "➕ Add karo"),
    "calc": ("🧮 Profit calculator", "🧮 Munafa calculator"),
}
PAGES = ["dashboard", "crops", "animals", "stock", "labour",
         "machines", "water", "profit", "alerts", "farms"]

# ------------------------------------------------------------------- logic
def yield_per_acre(qty_kg, acres):
    return round(qty_kg / acres, 1) if acres else 0


def profit(income, cost):
    return income - cost


def crop_profit(qty_kg, price_per_kg, cost):
    return profit(qty_kg * price_per_kg, cost)


def milk_profit(litres_day, price_per_litre, days, cost):
    return profit(litres_day * price_per_litre * days, cost)


def stock_requirement(per_day, days):
    return per_day * days


def low_stock(inventory=INVENTORY):
    return [r for r in inventory if r["Stock"] < r["Minimum"]]


def all_alerts(crops=CROPS, livestock=LIVESTOCK, inventory=INVENTORY, machinery=MACHINERY):
    out = []
    for c in crops:
        if c["Health"].lower() != "normal":
            out.append(f"🌱 {c['Crop']} ({c['Farm']}): {c['Health']} — check before spray")
    for a in livestock:
        if a["Health"].lower() != "normal":
            out.append(f"🐄 {a['ID']}: {a['Health']} — human/vet check, agent cannot give medicine")
    for r in low_stock(inventory):
        out.append(f"📦 Low stock: {r['Item']} {r['Stock']} {r['Unit']} "
                   f"(need at least {r['Minimum']}) — human approval to buy")
    for m in machinery:
        if "due" in m["Repair"].lower() or "check" in m["Repair"].lower():
            out.append(f"🚜 {m['Machine']}: {m['Repair']}")
    return out


def kpis(farms=FARMS, livestock=LIVESTOCK, labour=LABOUR, production=PRODUCTION):
    milk = sum(a["Milk L/day"] for a in livestock)
    crop_income = sum(p["Qty kg"] * p["Price PKR/kg"] for p in production)
    crop_cost = sum(p["Cost PKR"] for p in production)
    milk_income_month = milk * 200 * 30
    return {
        "farms": len(farms),
        "acres": sum(f["Acres"] for f in farms),
        "animals": len(livestock),
        "milk_today_L": milk,
        "feed_kg_day": sum(a["Feed kg/day"] for a in livestock),
        "workers_present": sum(1 for w in labour if w["Today"] == "Present"),
        "workers_total": len(labour),
        "low_stock_items": len(low_stock()),
        "alerts": len(all_alerts()),
        "crop_profit": crop_profit_total(production),
        "milk_profit_month": milk_profit(milk, 200, 30, 35000),
        "total_profit": crop_profit_total(production) + milk_profit(milk, 200, 30, 35000),
        "budget": sum(f["Budget PKR"] for f in farms),
    }


def crop_profit_total(production=PRODUCTION):
    return sum(crop_profit(p["Qty kg"], p["Price PKR/kg"], p["Cost PKR"])
               for p in production)


def spray_check(disease_sure, rain_today, wind_strong):
    """Before-you-spray safety check. Returns (verdict, reason_en, reason_ur)."""
    if not disease_sure:
        return ("⛔ DO NOT SPRAY YET",
                "Disease is not sure. Check leaf photo / expert first. Wrong spray wastes money.",
                "Bimari pakki nahi. Pehle patta check karo. Ghalat spray paisa zaya karta hai.")
    if rain_today:
        return ("⏳ WAIT",
                "Rain today. Spray will wash away. Wait for dry weather.",
                "Aaj barish hai. Spray dhul jayega. Khushk mosam ka wait karo.")
    if wind_strong:
        return ("⏳ WAIT",
                "Strong wind. Spray will fly away. Wait for calm weather.",
                "Tez hawa hai. Spray ur jayega. Hawa rukne ka wait karo.")
    return ("✅ SPRAY SAFE",
            "Disease sure, no rain, no strong wind. Spray is safe now.",
            "Bimari pakki, barish nahi, tez hawa nahi. Ab spray safe hai.")


def daily_schedule(irrigation=IRRIGATION, crops=CROPS, labour=LABOUR):
    plan = [f"{i['Time']} — 💧 Water {i['Field']} ({i['Farm']}), {i['Pump']}"
            for i in irrigation if i["Status"] == "Today"]
    plan += [f"🌱 Check {c['Crop']} ({c['Farm']}): {c['Next']}" for c in crops]
    plan += ["🐄 Feed animals morning + evening, record milk"]
    plan += [f"👷 {w['Worker']}: {w['Work']}" for w in labour if w["Today"] == "Present"]
    return plan


def demo_steps(lang=0):
    k = kpis()
    en = [
        ("1) Dashboard", f"{k['farms']} farms, {k['acres']} acres, {k['animals']} animals. "
         f"Milk today {k['milk_today_L']} L. All numbers on one screen."),
        ("2) Alerts", f"{k['alerts']} problems today. Example: Cotton whitefly, "
         "COW-02 low milk, Urea low stock. Agent flags, human decides."),
        ("3) Stock", f"{k['low_stock_items']} items low. Agent counts stock need, "
         "but cannot buy alone. Human approval needed."),
        ("4) Profit", f"Crop profit PKR {k['crop_profit']:,}. Milk profit/month "
         f"PKR {k['milk_profit_month']:,}. Total PKR {k['total_profit']:,}."),
        ("5) Safety", "Before spray, agent asks 3 questions. "
         "Big apps sell spray. This agent stops wrong spray."),
    ]
    ur = [
        ("1) Dashboard", f"{k['farms']} farm, {k['acres']} acre, {k['animals']} janwar. "
         f"Aaj doodh {k['milk_today_L']} L. Sab number ek screen par."),
        ("2) Alert", f"Aaj {k['alerts']} maslay. Misal: Cotton whitefly, "
         "COW-02 doodh kam, Urea stock kam. Agent batata hai, insan faisla karta hai."),
        ("3) Stock", f"{k['low_stock_items']} cheezain kam hain. Agent hisab lagata hai, "
         "lekin akela khareed nahi sakta. Insan ki ijazat lazmi hai."),
        ("4) Munafa", f"Fasal munafa PKR {k['crop_profit']:,}. Doodh munafa/mahina "
         f"PKR {k['milk_profit_month']:,}. Kul PKR {k['total_profit']:,}."),
        ("5) Safety", "Spray se pehle agent 3 sawal poochta hai. "
         "Bari apps spray bechti hain. Yeh agent ghalat spray rokta hai."),
    ]
    return ur if lang else en


# ---------------------------------------------------------------------- UI
def _df(rows):
    import pandas as pd
    return pd.DataFrame(rows)


def main():
    st.set_page_config(page_title="Advanced Farm Agent", page_icon="🌾", layout="wide")
    st.markdown("""
    <style>
      .stButton > button {font-size:20px !important; padding:16px 10px !important;
        border-radius:14px !important; font-weight:700 !important; width:100%;}
      div[data-testid="stMetricValue"] {font-size:34px !important;}
      div[data-testid="stMetricLabel"] {font-size:17px !important;}
      .big-card {background:#eaf7ea; border:2px solid #2e7d32; border-radius:16px;
        padding:18px; font-size:20px; line-height:1.5;}
      .alert-card {background:#fff3e0; border:2px solid #e65100; border-radius:14px;
        padding:12px 16px; font-size:18px; margin:6px 0;}
    </style>""", unsafe_allow_html=True)

    if "page" not in st.session_state:
        st.session_state.page = "dashboard"
    if "demo_step" not in st.session_state:
        st.session_state.demo_step = -1
    for key, base in [("crops", CROPS), ("animals", LIVESTOCK), ("stock", INVENTORY),
                      ("labour", LABOUR)]:
        st.session_state.setdefault(key, [dict(r) for r in base])

    # Language toggle — big and simple
    lang_name = st.radio("🌐 Language / Zuban", ["English", "Urdu (Roman)"],
                         horizontal=True)
    lang = 1 if lang_name.startswith("Urdu") else 0
    t = lambda key: T[key][lang]

    st.title(t("title"))
    st.write(t("sub"))

    # One-click demo
    if st.button(t("demo"), type="primary"):
        st.session_state.demo_step = 0
        st.session_state.page = "dashboard"
    if st.session_state.demo_step >= 0:
        steps = demo_steps(lang)
        i = st.session_state.demo_step
        title, text = steps[i]
        st.markdown(f'<div class="big-card"><b>{title}</b><br>{text}</div>',
                    unsafe_allow_html=True)
        st.progress((i + 1) / len(steps))
        if i < len(steps) - 1:
            if st.button(t("next"), type="primary"):
                st.session_state.demo_step = i + 1
                st.session_state.page = ["dashboard", "alerts", "stock",
                                         "profit", "alerts"][i + 1]
                st.rerun()
        elif st.button(t("finish"), type="primary"):
            st.session_state.demo_step = -1
            st.rerun()

    # Big-button navigation (2 rows of 5)
    for row in (PAGES[:5], PAGES[5:]):
        cols = st.columns(5)
        for col, page in zip(cols, row):
            if col.button(t(page), key=f"nav_{page}"):
                st.session_state.page = page
                st.rerun()
    st.divider()
    page = st.session_state.page
    k = kpis()

    if page == "dashboard":
        st.header(t("today"))
        c = st.columns(4)
        c[0].metric("🗺️ Farms / Acre", f"{k['farms']} / {k['acres']}")
        c[1].metric("🐄 Animals", k["animals"])
        c[2].metric("🥛 Milk today", f"{k['milk_today_L']} L")
        c[3].metric("👷 Workers present", f"{k['workers_present']}/{k['workers_total']}")
        c = st.columns(4)
        c[0].metric("🚩 Alerts", k["alerts"])
        c[1].metric("📦 Low stock", k["low_stock_items"])
        c[2].metric("🌱 Crop profit", f"PKR {k['crop_profit']:,}")
        c[3].metric("💰 Total profit", f"PKR {k['total_profit']:,}")
        left, right = st.columns(2)
        with left:
            st.subheader("🥛 Milk — last 7 days (L)")
            st.line_chart(_df(MILK_7_DAYS).set_index("Day"))
            st.subheader("🌱 Crop yield by farm (kg)")
            st.bar_chart(_df(PRODUCTION).set_index("Farm")["Qty kg"])
        with right:
            st.subheader("💰 Income vs Cost (PKR / month)")
            st.bar_chart(_df(MONTHS).set_index("Month"))
            st.subheader("📦 Stock vs Minimum")
            inv = _df(st.session_state.stock).set_index("Item")[["Stock", "Minimum"]]
            st.bar_chart(inv)
        st.subheader(t("alerts_today"))
        for a in all_alerts():
            st.markdown(f'<div class="alert-card">{a}</div>', unsafe_allow_html=True)
        st.subheader(t("schedule"))
        for s in daily_schedule():
            st.write("•", s)

    elif page == "crops":
        st.header(t("crops"))
        st.dataframe(_df(st.session_state.crops), use_container_width=True)
        st.subheader(t("calc"))
        a, b, c = st.columns(3)
        qty = a.number_input("Crop kg", 0, 100000, 2000)
        price = b.number_input("Price PKR/kg", 0, 10000, 100)
        cost = c.number_input("Total cost PKR", 0, 10000000, 80000)
        acres = st.number_input("Acres", 0.0, 1000.0, 2.0)
        st.metric("Yield / acre", f"{yield_per_acre(qty, acres)} kg")
        st.metric("Profit", f"PKR {crop_profit(qty, price, cost):,}")
        with st.expander(t("add") + " crop"):
            name = st.text_input("Crop name", "Wheat")
            farm = st.selectbox("Farm", [f["Farm"] for f in FARMS])
            if st.button(t("add"), key="add_crop"):
                st.session_state.crops.append(
                    {"Farm": farm, "Crop": name, "Stage": "New", "Acres": 1,
                     "Health": "Normal", "Next": "Check field"})
                st.rerun()

    elif page == "animals":
        st.header(t("animals"))
        st.dataframe(_df(st.session_state.animals), use_container_width=True)
        c = st.columns(3)
        c[0].metric("🥛 Milk today", f"{k['milk_today_L']} L")
        c[1].metric("🌾 Feed / day", f"{k['feed_kg_day']} kg")
        c[2].metric("💰 Milk profit / month", f"PKR {k['milk_profit_month']:,}")
        st.subheader("🥛 Milk — last 7 days (L)")
        st.area_chart(_df(MILK_7_DAYS).set_index("Day"))
        st.subheader(t("calc"))
        a, b, c = st.columns(3)
        litres = a.number_input("Milk L/day", 0, 1000, 27)
        price = b.number_input("Price PKR/L", 0, 1000, 200)
        cost = c.number_input("Monthly cost PKR", 0, 10000000, 35000)
        st.metric("Profit / month", f"PKR {milk_profit(litres, price, 30, cost):,}")

    elif page == "stock":
        st.header(t("stock"))
        st.dataframe(_df(st.session_state.stock), use_container_width=True)
        st.bar_chart(_df(st.session_state.stock).set_index("Item")[["Stock", "Minimum"]])
        for r in low_stock(st.session_state.stock):
            st.markdown(f'<div class="alert-card">📦 Low: {r["Item"]} '
                        f'{r["Stock"]} {r["Unit"]} (minimum {r["Minimum"]})</div>',
                        unsafe_allow_html=True)
        st.subheader("🧮 Stock need calculator")
        a, b = st.columns(2)
        per_day = a.number_input("Use per day", 0, 100000, 50)
        days = b.number_input("Days", 0, 365, 7)
        st.metric("Total need", stock_requirement(per_day, days))

    elif page == "labour":
        st.header(t("labour"))
        st.dataframe(_df(st.session_state.labour), use_container_width=True)
        st.bar_chart(_df(st.session_state.labour).set_index("Worker")["Done %"])
        st.metric("Present today", f"{k['workers_present']}/{k['workers_total']}")

    elif page == "machines":
        st.header(t("machines"))
        st.dataframe(_df(MACHINERY), use_container_width=True)
        st.bar_chart(_df(MACHINERY).set_index("Machine")["Fuel L"])
        for m in MACHINERY:
            if m["Repair"] != "OK":
                st.markdown(f'<div class="alert-card">🚜 {m["Machine"]}: {m["Repair"]}</div>',
                            unsafe_allow_html=True)

    elif page == "water":
        st.header(t("water"))
        st.dataframe(_df(IRRIGATION), use_container_width=True)
        st.bar_chart(_df(IRRIGATION).set_index("Field")["Hours"])
        st.subheader(t("schedule"))
        for s in daily_schedule():
            st.write("•", s)

    elif page == "profit":
        st.header(t("profit"))
        rows = [dict(p, **{"Yield/acre kg": yield_per_acre(p["Qty kg"], p["Acres"]),
                           "Income PKR": p["Qty kg"] * p["Price PKR/kg"],
                           "Profit PKR": crop_profit(p["Qty kg"], p["Price PKR/kg"],
                                                      p["Cost PKR"])})
                for p in PRODUCTION]
        st.dataframe(_df(rows), use_container_width=True)
        st.bar_chart(_df(rows).set_index("Item")["Profit PKR"])
        st.subheader("💰 Income vs Cost (PKR / month)")
        st.bar_chart(_df(MONTHS).set_index("Month"))
        c = st.columns(3)
        c[0].metric("🌱 Crop profit", f"PKR {k['crop_profit']:,}")
        c[1].metric("🥛 Milk profit / month", f"PKR {k['milk_profit_month']:,}")
        c[2].metric("💰 Total profit", f"PKR {k['total_profit']:,}")

    elif page == "alerts":
        st.header(t("alerts"))
        for a in all_alerts():
            st.markdown(f'<div class="alert-card">{a}</div>', unsafe_allow_html=True)
        st.subheader("🛡️ Before You Spray — Safety Check" if not lang
                     else "🛡️ Spray Se Pehle — Safety Check")
        sure = st.checkbox("Disease is sure / Bimari pakki hai")
        rain = st.checkbox("Rain today / Aaj barish hai")
        wind = st.checkbox("Strong wind / Tez hawa hai")
        verdict, en, ur = spray_check(sure, rain, wind)
        st.markdown(f'<div class="big-card"><b>{verdict}</b><br>{ur if lang else en}</div>',
                    unsafe_allow_html=True)
        st.subheader("⛔ Agent cannot do" if not lang else "⛔ Agent yeh nahi kar sakta")
        for r in (RESTRICTIONS_UR if lang else RESTRICTIONS_EN):
            st.write("•", r)

    elif page == "farms":
        st.header(t("farms"))
        st.dataframe(_df(FARMS), use_container_width=True)
        c = st.columns(3)
        c[0].metric("Farms", k["farms"])
        c[1].metric("Total acres", k["acres"])
        c[2].metric("Total budget", f"PKR {k['budget']:,}")


if __name__ == "__main__" and st is not None:
    main()
