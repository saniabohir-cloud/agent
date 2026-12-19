import os
from datetime import date, timedelta

import requests
import streamlit as st
from PIL import Image

st.set_page_config(page_title="Smart Farm | AgriMind AI", page_icon="🌱", layout="wide")

# ----------------------------- Theme ---------------------------------------
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&display=swap');
:root { color-scheme: light; }
html, body, [data-testid="stAppViewContainer"] { background:#eef0e6; }
[data-testid="stAppViewContainer"] > .main { background:#eef0e6; }
.block-container { padding-top:1.4rem; padding-bottom:3rem; max-width:1250px; }
[data-testid="stSidebar"] { background:#354638; }
[data-testid="stSidebar"] * { color:#f5f4e9 !important; }
[data-testid="stSidebar"] [data-baseweb="select"] * { color:#26352a !important; }
h1,h2,h3 { color:#25362b; letter-spacing:-.03em; }
p, label, .stMarkdown { color:#354438; }
div[data-testid="stMetric"] { background:#fffefa; border:1px solid #e1e3d8; padding:17px; border-radius:18px; }
.stButton > button { background:#53684f; color:white; border:0; border-radius:12px; min-height:42px; font-weight:600; }
.stButton > button:hover { background:#354638; color:white; border:0; }
[data-testid="stForm"] { background:#fffefa; border:1px solid #e1e3d8; padding:16px; border-radius:18px; }
[data-testid="stChatMessage"] { background:#fffefa; border-radius:16px; }
.sf-hero { background:linear-gradient(120deg,#354638,#65785b); color:#fffefa; border-radius:24px; padding:28px 30px; margin-bottom:18px; }
.sf-hero h1 { color:#fffefa !important; font-size:2.1rem; margin:0; }
.sf-hero p { color:#e2e8d7 !important; margin:.35rem 0 0; }
.sf-card { background:#fffefa; border:1px solid #e1e3d8; border-radius:18px; padding:17px 18px; min-height:110px; }
.sf-card h3 { margin:0 0 7px; font-size:1.02rem; }
.sf-muted { color:#788174; font-size:.86rem; }
.sf-pill { display:inline-block; background:#e9eddf; color:#485d43; border-radius:30px; padding:4px 10px; font-size:.75rem; font-weight:700; }
[data-testid="stDataFrame"] { border-radius:14px; overflow:hidden; }
@media(max-width:700px){ .block-container{padding-left:1rem;padding-right:1rem;} .sf-hero{padding:22px;} .sf-hero h1{font-size:1.65rem;} }
</style>
""", unsafe_allow_html=True)

# -------------------------- Session demo data ------------------------------
def init_state():
    defaults = {
        "crops": [
            {"name":"Wheat", "area":5.0, "status":"Growing", "planting_date":date.today()-timedelta(days=55)},
            {"name":"Rice", "area":3.0, "status":"Planned", "planting_date":date.today()+timedelta(days=10)},
        ],
        "workers": [{"name":"Farm Supervisor", "role":"Supervisor", "phone":""},
                   {"name":"Field Worker", "role":"Field worker", "phone":""}],
        "records": [], "tasks": [
            {"task":"Inspect wheat leaves", "when":date.today(), "priority":"High", "done":False},
            {"task":"Check vegetable irrigation", "when":date.today(), "priority":"Normal", "done":False},
        ],
        "chat": [], "expenses": [], "alerts": []
    }
    for k,v in defaults.items():
        if k not in st.session_state: st.session_state[k] = v
init_state()

# ------------------------------ Helpers ------------------------------------
def gemini_key():
    try: return st.secrets.get("GEMINI_API_KEY", "")
    except Exception: return os.getenv("GEMINI_API_KEY", "")

def ask_gemini(prompt, image_bytes=None, image_mime="image/jpeg"):
    key = gemini_key()
    if not key: return "Gemini API key is not configured yet. Add GEMINI_API_KEY in Streamlit Secrets to enable AI answers."
    model = "gemini-2.5-flash"
    try:
        parts = [{"text": prompt}]
        if image_bytes:
            import base64
            parts.append({"inline_data":{"mime_type":image_mime, "data":base64.b64encode(image_bytes).decode()}})
        url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent?key={key}"
        res = requests.post(url, json={"contents":[{"parts":parts}], "generationConfig":{"temperature":0.4}}, timeout=45)
        res.raise_for_status()
        return res.json()["candidates"][0]["content"]["parts"][0]["text"]
    except Exception as e:
        return f"I couldn't reach Gemini right now. Please try again. ({type(e).__name__})"

def weather_for(city):
    geo = requests.get("https://geocoding-api.open-meteo.com/v1/search", params={"name":city,"count":1,"language":"en","format":"json"}, timeout=20).json()
    if not geo.get("results"): raise ValueError("City not found. Try a nearby larger city.")
    p=geo["results"][0]
    data=requests.get("https://api.open-meteo.com/v1/forecast", params={"latitude":p["latitude"],"longitude":p["longitude"],"current":"temperature_2m,relative_humidity_2m,precipitation,wind_speed_10m", "daily":"temperature_2m_max,temperature_2m_min,precipitation_probability_max","forecast_days":3,"timezone":"auto"}, timeout=20).json()
    return p,data

def card(title, value, note=""):
    st.markdown(f'<div class="sf-card"><div class="sf-muted">{title}</div><h2 style="margin:7px 0 2px">{value}</h2><div class="sf-muted">{note}</div></div>',unsafe_allow_html=True)

# ------------------------------ Sidebar ------------------------------------
with st.sidebar:
    st.markdown("# 🌱 Smart Farm")
    st.caption("AgriMind AI · Grow smarter. Farm better.")
    city=st.text_input("Your farm city", value=st.session_state.get("city","Karachi"), key="city_input")
    st.session_state["city"]=city
    page=st.radio("NAVIGATION", ["Dashboard","Farm Management","Daily Tasks","AI Farm Assistant","Crop Disease Check","Crop Guide","Weather Insights","Spray & Irrigation","Fertilizer Calculator","Market & Profit","Farm Calendar","Harvest Alerts","Reports"], label_visibility="collapsed")
    st.divider()
    st.caption("DEMO MODE · Your changes are held in this browser session.")

# ------------------------------ Dashboard ----------------------------------
if page == "Dashboard":
    st.markdown(f'<div class="sf-hero"><h1>Good day, Farmer! 🌿</h1><p>Your farm at a glance · {date.today().strftime("%A, %d %B %Y")}</p></div>',unsafe_allow_html=True)
    total_area=sum(float(c["area"]) for c in st.session_state.crops)
    growing=sum(1 for c in st.session_state.crops if c["status"]=="Growing")
    open_tasks=sum(1 for t in st.session_state.tasks if not t["done"])
    cols=st.columns(4)
    for col, title, value, note in zip(cols,["Crops registered","Cultivated area","Farm workers","Tasks to do"],[len(st.session_state.crops),f"{total_area:g} acres",len(st.session_state.workers),open_tasks],[f"{growing} currently growing","Across your farm","Team members","Today's open work"]):
        with col: card(title,value,note)
    st.write("")
    left,right=st.columns([1.25,1])
    with left:
        st.subheader("Today's tasks")
        today_tasks=[t for t in st.session_state.tasks if t["when"]==date.today()]
        if not today_tasks: st.info("No tasks scheduled for today. Add one in Daily Tasks.")
        for i,t in enumerate(today_tasks):
            c1,c2=st.columns([5,1])
            c1.markdown(f"**{t['task']}**  ·  `{t['priority']}`")
            if c2.checkbox("Done",value=t["done"],key=f"dashdone{i}"):
                t["done"]=True
    with right:
        st.subheader("Weather snapshot")
        if st.button("Check local weather",key="dashweather"):
            try:
                p,w=weather_for(city); cur=w["current"]
                st.metric(f"{p['name']} temperature",f"{cur['temperature_2m']}°C")
                st.write(f"Humidity: {cur['relative_humidity_2m']}% · Wind: {cur['wind_speed_10m']} km/h")
                st.caption("Forecast data from Open-Meteo.")
            except Exception as e: st.warning(str(e))
    st.subheader("Farm management")
    tiles=st.columns(3)
    for c,(ic,txt,desc) in zip(tiles,[("🌾","Crop management","Track crop area and growth"),("📦","Inventory & records","Keep track of farm activity"),("🤖","AgriMind AI","Get practical farming guidance")]):
        with c: st.markdown(f'<div class="sf-card"><h3>{ic} {txt}</h3><div class="sf-muted">{desc}</div></div>',unsafe_allow_html=True)

# --------------------------- Farm Management -------------------------------
elif page == "Farm Management":
    st.title("Farm Management")
    tab1,tab2,tab3=st.tabs(["🌱 Crops","👩‍🌾 Workers","📦 Farm records"])
    with tab1:
        st.subheader("Register a crop")
        with st.form("crop_form"):
            a,b=st.columns(2); name=a.selectbox("Crop",["Wheat","Rice","Maize","Cotton","Sugarcane","Tomato","Potato","Onion","Other"]); area=b.number_input("Area (acres)",min_value=.1,value=1.0,step=.1)
            c,d=st.columns(2); status=c.selectbox("Status",["Planned","Growing","Needs attention","Harvested"]); planted=d.date_input("Planting date",value=date.today())
            if st.form_submit_button("Add crop"):
                st.session_state.crops.append({"name":name,"area":area,"status":status,"planting_date":planted}); st.success("Crop added.")
        if st.session_state.crops:
            st.dataframe([{"Crop":c["name"],"Area (acres)":c["area"],"Status":c["status"],"Planting date":c["planting_date"]} for c in st.session_state.crops],use_container_width=True,hide_index=True)
            names=[f"{i+1}. {c['name']} · {c['area']} acres" for i,c in enumerate(st.session_state.crops)]
            rem=st.selectbox("Select crop to remove",names)
            if st.button("Remove selected crop"): st.session_state.crops.pop(names.index(rem)); st.rerun()
    with tab2:
        with st.form("worker_form"):
            n=st.text_input("Worker name"); role=st.selectbox("Role",["Supervisor","Field worker","Machine operator","Other"]); phone=st.text_input("Phone (optional)")
            if st.form_submit_button("Add worker"):
                if n.strip(): st.session_state.workers.append({"name":n.strip(),"role":role,"phone":phone.strip()}); st.success("Worker added.")
                else: st.error("Enter a worker name.")
        st.dataframe(st.session_state.workers,use_container_width=True,hide_index=True)
        if st.session_state.workers:
            wi=st.selectbox("Remove worker",range(len(st.session_state.workers)),format_func=lambda i:st.session_state.workers[i]["name"])
            if st.button("Remove selected worker"): st.session_state.workers.pop(wi); st.rerun()
    with tab3:
        with st.form("record_form"):
            cat=st.selectbox("Record type",["Expense","Harvest","Purchase","Maintenance","Other"]); desc=st.text_input("Description"); amount=st.number_input("Amount (PKR)",min_value=0.0,value=0.0,step=500.0); rdate=st.date_input("Date",value=date.today())
            if st.form_submit_button("Save farm record"):
                st.session_state.records.append({"type":cat,"description":desc,"amount":amount,"date":rdate}); st.success("Record saved for this session.")
        if st.session_state.records: st.dataframe(st.session_state.records,use_container_width=True,hide_index=True)
        else: st.info("No farm records yet.")

# ----------------------------- Daily Tasks ---------------------------------
elif page == "Daily Tasks":
    st.title("Day tasks")
    with st.form("task_form"):
        task=st.text_input("Task description"); when=st.date_input("Task date",value=date.today()); priority=st.selectbox("Priority",["Normal","Medium","High"])
        if st.form_submit_button("Add task"):
            if task.strip(): st.session_state.tasks.append({"task":task.strip(),"when":when,"priority":priority,"done":False}); st.success("Task added.")
    for i,t in enumerate(st.session_state.tasks):
        c1,c2,c3=st.columns([5,2,1]); done=c1.checkbox(f"{t['task']} · {t['when']} · {t['priority']}",value=t["done"],key=f"task_{i}"); t["done"]=done
        c2.write("Completed" if done else "Open")
        if c3.button("Delete",key=f"del_task_{i}"): st.session_state.tasks.pop(i); st.rerun()

# -------------------------- AI Farm Assistant ------------------------------
elif page == "AI Farm Assistant":
    st.title("🤖 Kisan Dost · AI Farm Assistant")
    st.caption("Ask about crops, pests, soil, fertilizer, irrigation, weather or farm business.")
    for role,content in st.session_state.chat:
        with st.chat_message(role): st.markdown(content)
    q=st.chat_input("Ask your farming question in English or Urdu…")
    if q:
        st.session_state.chat.append(("user",q))
        context="You are Kisan Dost, a careful agriculture assistant for farmers in Pakistan. Give practical, clear advice. Ask for crop stage and symptoms when needed. Do not invent pesticide doses. Encourage label directions and local agriculture extension advice. Answer in the language used by the farmer."
        with st.spinner("Kisan Dost is thinking…"):
            answer=ask_gemini(context+"\nFarmer question: "+q)
        st.session_state.chat.append(("assistant",answer)); st.rerun()
    if st.button("Clear chat"): st.session_state.chat=[]; st.rerun()

# ------------------------- Crop Disease Check ------------------------------
elif page == "Crop Disease Check":
    st.title("📷 Crop Disease Check")
    st.warning("This is an AI-assisted visual review, not a confirmed diagnosis. Image colour alone cannot reliably identify plant disease. Confirm with an agriculture expert before treatment.")
    crop=st.selectbox("Crop in the photo",["Wheat","Rice","Maize","Cotton","Tomato","Potato","Other"])
    up=st.file_uploader("Upload a clear crop or leaf photo",type=["jpg","jpeg","png"])
    if up:
        img=Image.open(up).convert("RGB"); st.image(img,caption="Uploaded crop image",use_container_width=True)
        if st.button("Ask AI to review this image"):
            prompt=f"Review this photo of {crop}. Describe only visible symptoms, possible causes (clearly mark uncertainty), what extra information is needed, safe immediate steps, and when to contact an agriculture officer. Do not claim certainty or prescribe pesticide dosage."
            with st.spinner("Reviewing image…"):
                mime = "image/png" if up.type == "image/png" else "image/jpeg"
                st.markdown(ask_gemini(prompt, up.getvalue(), mime))

# ------------------------------ Crop Guide ---------------------------------
elif page == "Crop Guide":
    st.title("🌱 Crop Guide")
    guides={"Wheat":"Sow in the locally recommended season; use certified seed, prepare a fine seedbed, and irrigate at critical growth stages. Scout regularly for rust and aphids.","Rice":"Use a locally suitable variety and healthy seedlings. Manage water carefully, keep fields monitored for weeds and pests, and harvest at suitable grain maturity.","Maize":"Choose a suitable hybrid/variety, plant at recommended spacing, manage weeds early, and monitor fall armyworm and nutrient stress.","Cotton":"Use approved seed, follow local sowing windows, scout for whitefly and bollworms, and use integrated pest management.","Tomato":"Use healthy seedlings, support plants, avoid prolonged leaf wetness, and monitor for blight, whitefly and fruit borer.","Potato":"Use certified seed tubers, maintain drainage, earth up plants, and monitor for late blight.","Onion":"Use healthy seedlings or sets, avoid waterlogging, and cure bulbs properly after harvest."}
    crop=st.selectbox("Choose a crop",list(guides)); st.markdown(f'<div class="sf-card"><h3>{crop} growing notes</h3>{guides[crop]}</div>',unsafe_allow_html=True)
    st.caption("General guidance only. Variety, district, soil test and local extension recommendations take priority.")

# ----------------------------- Weather -------------------------------------
elif page == "Weather Insights":
    st.title("🌦️ Weather Insights")
    if st.button("Get weather for "+city):
        try:
            p,w=weather_for(city); cur=w["current"]; st.subheader(f"{p['name']}, {p.get('country','')}")
            a,b,c,d=st.columns(4); a.metric("Temperature",f"{cur['temperature_2m']}°C"); b.metric("Humidity",f"{cur['relative_humidity_2m']}%"); c.metric("Rain now",f"{cur['precipitation']} mm"); d.metric("Wind",f"{cur['wind_speed_10m']} km/h")
            st.subheader("3-day outlook")
            for i,day in enumerate(w["daily"]["time"]): st.write(f"**{day}** · High {w['daily']['temperature_2m_max'][i]}°C · Low {w['daily']['temperature_2m_min'][i]}°C · Rain chance {w['daily']['precipitation_probability_max'][i]}%")
        except Exception as e: st.error(f"Weather could not be loaded: {e}")

# ------------------------- Spray & Irrigation ------------------------------
elif page == "Spray & Irrigation":
    st.title("💧 Spray & Irrigation Advisor")
    st.write("Use the forecast as one input only. Check soil moisture, crop stage, wind and product label before spraying or irrigating.")
    if st.button("Check weather conditions"):
        try:
            p,w=weather_for(city); cur=w["current"]; st.metric("Wind speed",f"{cur['wind_speed_10m']} km/h"); st.metric("Current rain",f"{cur['precipitation']} mm")
            if cur["precipitation"]>0: st.warning("Rain is currently reported. Avoid making a spray decision without checking the product label and forecast.")
            elif cur["wind_speed_10m"]>15: st.warning("Wind is elevated. Drift risk may be higher; follow label limits and local guidance.")
            else: st.info("No immediate rain or high-wind flag from current weather. This does not guarantee spraying is safe.")
            st.caption("Irrigation must be decided using field soil moisture and crop stage; this app has no soil sensors.")
        except Exception as e: st.error(str(e))

# -------------------------- Fertilizer -------------------------------------
elif page == "Fertilizer Calculator":
    st.title("🧪 Fertilizer Calculator")
    st.info("This calculator converts a fertilizer rate you enter into a total quantity. It does not prescribe a rate; use your soil test and local agronomist recommendation.")
    acres=st.number_input("Farm area (acres)",min_value=.1,value=1.0,step=.1); rate=st.number_input("Recommended product rate (kg per acre)",min_value=0.0,value=50.0,step=1.0); bag=st.number_input("Bag size (kg)",min_value=1.0,value=50.0,step=1.0)
    if st.button("Calculate quantity"):
        kg=acres*rate; st.success(f"Total required: {kg:,.1f} kg ({kg/bag:,.2f} bags of {bag:g} kg).")

# -------------------------- Market & Profit -------------------------------
elif page == "Market & Profit":
    st.title("💰 Market & Profit")
    st.caption("Enter a current mandi rate from a trusted local source. Rates vary by quality, market and date.")
    acres=st.number_input("Area (acres)",min_value=.1,value=1.0,step=.1); yield_acre=st.number_input("Expected yield per acre (maunds)",min_value=0.0,value=40.0); price=st.number_input("Selling price (PKR per maund)",min_value=0.0,value=3900.0,step=50.0); cost=st.number_input("Total farm cost (PKR)",min_value=0.0,value=80000.0,step=1000.0)
    if st.button("Estimate farm profit"):
        revenue=acres*yield_acre*price; profit=revenue-cost; a,b,c=st.columns(3); a.metric("Expected revenue",f"Rs {revenue:,.0f}"); b.metric("Total cost",f"Rs {cost:,.0f}"); c.metric("Estimated profit",f"Rs {profit:,.0f}"); st.write(f"Break-even yield: {(cost/(acres*price)) if acres*price else 0:,.2f} maunds per acre")

# ------------------------------ Calendar -----------------------------------
elif page == "Farm Calendar":
    st.title("📅 Farming Calendar")
    crop=st.selectbox("Crop",["Wheat","Rice","Maize","Cotton","Vegetables"]); sow=date_input=date.today()-timedelta(days=30)
    sow=st.date_input("Sowing date",value=sow); age=(date.today()-sow).days
    st.metric("Days since sowing",f"{age} days")
    st.write("Use this as a planning reminder; actual operations depend on crop variety, weather, soil and district recommendations.")
    milestones=[("Field scouting",7),("Early weed check",20),("Review crop nutrition",30),("Mid-season field inspection",55),("Pre-harvest planning",100)]
    for label,days in milestones:
        target=sow+timedelta(days=days); st.write(f"**{label}** · {target:%d %b %Y} · {'Due / review' if target<=date.today() else 'Upcoming'}")

# ------------------------------ Alerts -------------------------------------
elif page == "Harvest Alerts":
    st.title("🔔 Harvest Alerts")
    st.caption("This records a reminder in this browser session. It does not send email or SMS notifications.")
    with st.form("alert_form"):
        acrop=st.selectbox("Crop",["Wheat","Rice","Maize","Cotton","Other"]); harvest=date.today()+timedelta(days=30); hdate=st.date_input("Expected harvest date",value=harvest); note=st.text_input("Reminder note (optional)")
        if st.form_submit_button("Save harvest reminder"):
            st.session_state.alerts.append({"crop":acrop,"date":hdate,"note":note}); st.success("Reminder saved for this session.")
    if st.session_state.alerts: st.dataframe(st.session_state.alerts,use_container_width=True,hide_index=True)

# -------------------------------- Reports ----------------------------------
elif page == "Reports":
    st.title("📊 Farm Business Reports")
    total_area=sum(float(c["area"]) for c in st.session_state.crops); expenses=sum(float(r.get("amount",0)) for r in st.session_state.records if r["type"]=="Expense")
    a,b,c=st.columns(3); a.metric("Registered crops",len(st.session_state.crops)); b.metric("Total area",f"{total_area:g} acres"); c.metric("Recorded expenses",f"Rs {expenses:,.0f}")
    st.subheader("Crop summary")
    if st.session_state.crops: st.dataframe(st.session_state.crops,use_container_width=True,hide_index=True)
    else: st.info("Add crops in Farm Management to see a summary.")
    st.subheader("Farm activity records")
    if st.session_state.records: st.dataframe(st.session_state.records,use_container_width=True,hide_index=True)
    else: st.info("No farm activity records have been added yet.")

st.divider()
st.caption("Smart Farm + AgriMind AI · Demo mode until secure sign-in is added · AI and agronomy outputs should be checked against local expert advice.")
