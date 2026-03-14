import streamlit as st
import pandas as pd
import math
import folium
import streamlit.components.v1 as components
from datetime import datetime

st.set_page_config(
    page_title="FireDispatch Pro — Chennai",
    page_icon="🔥",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');

html, body, [class*="css"] { font-family: 'Inter', sans-serif !important; background: #f8f9fa !important; }

h1 { font-size: 2rem !important; font-weight: 800 !important; color: #111 !important; letter-spacing: -0.5px !important; }
h2 { font-size: 1.4rem !important; font-weight: 700 !important; color: #111 !important; }
h3 { font-size: 1.1rem !important; font-weight: 600 !important; color: #333 !important; }

div[data-testid="stMetricValue"] { font-size: 1.6rem !important; font-weight: 800 !important; color: #111 !important; }
div[data-testid="stMetricLabel"] { font-size: 0.8rem !important; font-weight: 600 !important; color: #888 !important; text-transform: uppercase !important; letter-spacing: 0.5px !important; }

.stTextInput input, .stTextArea textarea {
    font-size: 15px !important;
    padding: 10px 14px !important;
    border-radius: 8px !important;
    border: 1.5px solid #ddd !important;
    background: #fff !important;
    color: #111 !important;
}
.stTextInput input:focus, .stTextArea textarea:focus {
    border-color: #c0392b !important;
    box-shadow: 0 0 0 3px rgba(192,57,43,0.1) !important;
}
.stSelectbox > div > div {
    font-size: 15px !important;
    border-radius: 8px !important;
    border: 1.5px solid #ddd !important;
    background: #fff !important;
}
.stTextInput label, .stTextArea label, .stSelectbox label {
    font-size: 13px !important;
    font-weight: 600 !important;
    color: #555 !important;
    text-transform: uppercase !important;
    letter-spacing: 0.4px !important;
    margin-bottom: 4px !important;
}

.stButton > button {
    font-size: 15px !important;
    font-weight: 700 !important;
    padding: 12px 28px !important;
    border-radius: 8px !important;
    width: 100% !important;
    transition: all 0.15s ease !important;
    letter-spacing: 0.2px !important;
}
.stButton > button[kind="primary"] {
    background: #c0392b !important;
    color: white !important;
    border: none !important;
    box-shadow: 0 2px 8px rgba(192,57,43,0.3) !important;
}
.stButton > button[kind="primary"]:hover { background: #a93226 !important; }
.stButton > button[kind="secondary"] {
    background: #fff !important;
    color: #111 !important;
    border: 1.5px solid #ccc !important;
}

section[data-testid="stSidebar"] { background: #1a1a2e !important; }
section[data-testid="stSidebar"] * { color: #e8e8e8 !important; font-size: 14px !important; }
section[data-testid="stSidebar"] h1 { font-size: 1.2rem !important; color: #fff !important; }
section[data-testid="stSidebar"] hr { border-color: rgba(255,255,255,0.15) !important; }

.stAlert > div { font-size: 15px !important; font-weight: 600 !important; border-radius: 8px !important; }

div[data-testid="stMetric"] {
    background: #fff !important;
    border: 1px solid #eee !important;
    border-radius: 10px !important;
    padding: 16px !important;
    box-shadow: 0 1px 4px rgba(0,0,0,0.06) !important;
}

#MainMenu, footer, header { visibility: hidden; }
</style>
""", unsafe_allow_html=True)

# ── Data ──────────────────────────────────────────────────────────────────────
STATIONS = [
    {"name": "Anna Nagar Fire Station",     "lat": 13.0850, "lon": 80.2101},
    {"name": "T Nagar Fire Station",        "lat": 13.0418, "lon": 80.2341},
    {"name": "Guindy Fire Station",         "lat": 13.0067, "lon": 80.2206},
    {"name": "Adyar Fire Station",          "lat": 13.0012, "lon": 80.2565},
    {"name": "Royapuram Fire Station",      "lat": 13.1132, "lon": 80.2913},
    {"name": "Egmore Fire Station",         "lat": 13.0732, "lon": 80.2609},
    {"name": "Tambaram Fire Station",       "lat": 12.9249, "lon": 80.1000},
    {"name": "Perambur Fire Station",       "lat": 13.1167, "lon": 80.2333},
    {"name": "Mylapore Fire Station",       "lat": 13.0368, "lon": 80.2676},
    {"name": "Ambattur Fire Station",       "lat": 13.1143, "lon": 80.1548},
    {"name": "Sholinganallur Fire Station", "lat": 12.9010, "lon": 80.2279},
    {"name": "Tondiarpet Fire Station",     "lat": 13.1200, "lon": 80.2900},
]

AREAS = {
    "Anna Nagar":     {"lat": 13.0878, "lon": 80.2100},
    "T Nagar":        {"lat": 13.0418, "lon": 80.2341},
    "Guindy":         {"lat": 13.0100, "lon": 80.2200},
    "Adyar":          {"lat": 13.0067, "lon": 80.2572},
    "Egmore":         {"lat": 13.0732, "lon": 80.2609},
    "Royapuram":      {"lat": 13.1100, "lon": 80.2900},
    "Tambaram":       {"lat": 12.9249, "lon": 80.1000},
    "Perambur":       {"lat": 13.1167, "lon": 80.2333},
    "Mylapore":       {"lat": 13.0368, "lon": 80.2676},
    "Ambattur":       {"lat": 13.1143, "lon": 80.1548},
    "Sholinganallur": {"lat": 12.9010, "lon": 80.2279},
    "Velachery":      {"lat": 12.9815, "lon": 80.2180},
    "Porur":          {"lat": 13.0358, "lon": 80.1567},
    "Chromepet":      {"lat": 12.9516, "lon": 80.1462},
    "Nungambakkam":   {"lat": 13.0569, "lon": 80.2425},
    "Kodambakkam":    {"lat": 13.0500, "lon": 80.2200},
    "Vadapalani":     {"lat": 13.0500, "lon": 80.2120},
    "Kolathur":       {"lat": 13.1200, "lon": 80.2200},
    "Avadi":          {"lat": 13.1067, "lon": 80.1000},
    "Manali":         {"lat": 13.1700, "lon": 80.2600},
}

INC_TYPES = [
    "Building Fire", "Vehicle Fire", "Forest / Wildfire",
    "Explosion", "Hazardous Material", "Industrial Fire",
    "Residential Fire", "Electrical Fire",
]
SEVERITY = ["Low", "Medium", "High", "Critical"]

# ── Traffic Data ──────────────────────────────────────────────────────────────
@st.cache_data
def load_traffic():
    try:
        df = pd.read_csv("traffic.csv", parse_dates=["DateTime"])
        df["hour"] = df["DateTime"].dt.hour
        hourly = df.groupby("hour")["Vehicles"].mean().to_dict()
        max_v  = max(hourly.values())
        return {h: round(1.0 + (v / max_v) * 1.5, 3) for h, v in hourly.items()}
    except:
        return {h: (2.0 if 7 <= h <= 9 or 17 <= h <= 20 else
                    1.5 if 10 <= h <= 16 else 1.1) for h in range(24)}

TRAFFIC = load_traffic()

# ── Core Logic ────────────────────────────────────────────────────────────────
def haversine(lat1, lon1, lat2, lon2):
    R = 6371
    dlat = math.radians(lat2 - lat1)
    dlon = math.radians(lon2 - lon1)
    a = (math.sin(dlat/2)**2
         + math.cos(math.radians(lat1))
         * math.cos(math.radians(lat2))
         * math.sin(dlon/2)**2)
    return round(R * 2 * math.atan2(math.sqrt(a), math.sqrt(1-a)), 2)

def calc_eta(dist_km, hour):
    return round((dist_km / 40) * 60 * TRAFFIC.get(hour, 1.3), 1)

def rank_stations(ilat, ilon, hour):
    results = []
    for s in STATIONS:
        dist = haversine(s["lat"], s["lon"], ilat, ilon)
        eta  = calc_eta(dist, hour)
        results.append({**s, "distance_km": dist, "eta_min": eta})
    results.sort(key=lambda x: x["eta_min"])
    return results

# ── Session State ─────────────────────────────────────────────────────────────
for k, v in {
    "page": "login", "logged_in": False,
    "incident": None, "ranked": None, "dispatch_time": None,
    "officer": "", "room": "", "login_time": "",
}.items():
    if k not in st.session_state:
        st.session_state[k] = v

# ── Sidebar ───────────────────────────────────────────────────────────────────
if st.session_state.logged_in:
    with st.sidebar:
        st.image("https://img.icons8.com/color/96/fire-truck.png", width=68)
        st.title("FireDispatch Pro")
        st.caption("Chennai Fire Department")
        st.divider()
        st.markdown(f"**Officer:** {st.session_state.officer}")
        st.markdown(f"**Room:** {st.session_state.room}")
        st.markdown(f"**Login:** {st.session_state.login_time}")
        st.divider()
        st.markdown("### Navigation")
        for key, label in [
            ("incident", "📋  New Incident"),
            ("analysis",  "🗺  Route Analysis"),
            ("dispatch",  "🚒  Dispatch"),
            ("tracking",  "📡  Live Tracking"),
        ]:
            if st.session_state.page == key:
                st.markdown(f"**▶  {label}**")
            else:
                st.markdown(f"&nbsp;&nbsp;&nbsp;&nbsp;{label}")
        st.divider()
        if st.button("Logout", key="logout_btn"):
            for k in list(st.session_state.keys()):
                del st.session_state[k]
            st.rerun()
        st.caption("No API needed · Dataset powered")


# ═══════════════════════════════════════════════════════════════════════════════
# PAGE 1 — LOGIN
# ═══════════════════════════════════════════════════════════════════════════════
def page_login():
    st.markdown("<br><br>", unsafe_allow_html=True)
    _, col, _ = st.columns([1, 1.4, 1])
    with col:
        st.image("https://img.icons8.com/color/96/fire-truck.png", width=80)
        st.title("FireDispatch Pro")
        st.markdown("### Chennai Emergency Fire Response System")
        st.divider()
        st.markdown("## Control Room Login")
        st.markdown("")

        officer  = st.text_input("Officer ID",   placeholder="e.g. OFF-2024-001",  key="li_officer")
        password = st.text_input("Password",     placeholder="Enter password",      key="li_pass", type="password")
        room     = st.text_input("Control Room", placeholder="e.g. Chennai Central HQ", key="li_room")
        st.markdown("")

        if st.button("Enter Control Room", type="primary", key="login_btn"):
            if officer and password and room:
                st.session_state.logged_in  = True
                st.session_state.officer    = officer
                st.session_state.room       = room
                st.session_state.login_time = datetime.now().strftime("%d %b %Y, %H:%M")
                st.session_state.page       = "incident"
                st.rerun()
            else:
                st.error("Please fill all fields.")

        st.caption("Demo mode — any credentials work")


# ═══════════════════════════════════════════════════════════════════════════════
# PAGE 2 — NEW INCIDENT
# ═══════════════════════════════════════════════════════════════════════════════
def page_incident():
    st.title("📋  New Incident Report")
    st.markdown("### Fill in the details below to begin the dispatch process.")
    st.divider()

    col1, col2 = st.columns(2, gap="large")

    with col1:
        st.markdown("### 📍  Incident Location")
        area     = st.selectbox("Select Area in Chennai", list(AREAS.keys()), key="inc_area")
        landmark = st.text_input("Landmark / Street", placeholder="e.g. Near Spencer Plaza, 3rd floor", key="inc_land")

        st.markdown("")
        st.markdown("### 🔥  Incident Details")
        inc_type = st.selectbox("Incident Type", INC_TYPES, key="inc_type")
        severity = st.selectbox("Severity Level", SEVERITY, index=2, key="inc_sev")

    with col2:
        st.markdown("### 📞  Caller Information")
        caller = st.text_input("Caller Name",  placeholder="Full name of caller", key="inc_caller")
        phone  = st.text_input("Phone Number", placeholder="+91 XXXXX XXXXX",     key="inc_phone")

        st.markdown("")
        st.markdown("### 📝  Situation Notes")
        notes = st.text_area(
            "Describe the situation",
            placeholder="Number of people trapped, floor number, visible flames, gas leak...",
            height=160,
            key="inc_notes",
        )

    st.markdown("")
    st.divider()

    if st.button("🔍  Find Nearest Fire Stations and Calculate ETA", type="primary", key="find_btn"):
        coords = AREAS[area]
        hour   = datetime.now().hour
        ranked = rank_stations(coords["lat"], coords["lon"], hour)

        st.session_state.incident = {
            "id":       f"INC-{datetime.now().strftime('%Y%m%d%H%M%S')}",
            "area":     area,
            "landmark": landmark or "—",
            "lat":      coords["lat"],
            "lon":      coords["lon"],
            "type":     inc_type,
            "severity": severity,
            "caller":   caller or "—",
            "phone":    phone or "—",
            "notes":    notes or "—",
            "time":     datetime.now().strftime("%d %b %Y, %H:%M:%S"),
            "hour":     hour,
        }
        st.session_state.ranked = ranked
        st.session_state.page   = "analysis"
        st.rerun()


# ═══════════════════════════════════════════════════════════════════════════════
# PAGE 3 — ROUTE ANALYSIS
# ═══════════════════════════════════════════════════════════════════════════════
def page_analysis():
    inc    = st.session_state.incident
    ranked = st.session_state.ranked
    best   = ranked[0]

    st.title("🗺  Route Analysis")
    st.markdown(f"### Incident {inc['id']}  —  {inc['type']}  —  Severity: {inc['severity']}")
    st.divider()

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Area",     inc["area"])
    c2.metric("Type",     inc["type"])
    c3.metric("Severity", inc["severity"])
    c4.metric("Time",     inc["time"].split(",")[1].strip())

    st.divider()
    st.success(
        f"Found {len(ranked)} fire stations  —  "
        f"Best: {best['name']}  —  "
        f"ETA: {best['eta_min']} minutes  —  "
        f"Distance: {best['distance_km']} km"
    )
    st.markdown("")

    map_col, list_col = st.columns([1.6, 1], gap="large")

    with map_col:
        st.markdown("### Station Map")
        m = folium.Map(
            location=[inc["lat"], inc["lon"]],
            zoom_start=12,
            tiles="CartoDB positron",
        )

        # Incident marker
        folium.Marker(
            location=[inc["lat"], inc["lon"]],
            tooltip="INCIDENT: " + inc["area"],
            popup="INCIDENT: " + inc["area"] + " | " + inc["type"],
            icon=folium.Icon(color="red", icon="home"),
        ).add_to(m)

        icon_colors = ["green","blue","orange","purple","darkred",
                       "cadetblue","darkgreen","lightred","beige","gray"]

        for i, s in enumerate(ranked):
            c = icon_colors[i % len(icon_colors)]
            rank_txt = "BEST: " if i == 0 else str(i+1) + ". "
            tip = rank_txt + s["name"] + " | ETA: " + str(s["eta_min"]) + " min | " + str(s["distance_km"]) + " km"

            folium.Marker(
                location=[s["lat"], s["lon"]],
                tooltip=tip,
                popup=tip,
                icon=folium.Icon(color=c, icon="star" if i == 0 else "info-sign"),
            ).add_to(m)

            folium.PolyLine(
                locations=[[s["lat"], s["lon"]], [inc["lat"], inc["lon"]]],
                color="#00c853" if i == 0 else "#cccccc",
                weight=6 if i == 0 else 2,
                opacity=1.0 if i == 0 else 0.4,
            ).add_to(m)

        components.html(m._repr_html_(), height=500)

    with list_col:
        st.markdown("### Stations Ranked by ETA")
        st.markdown("")
        for i, s in enumerate(ranked):
            if i == 0:
                bg, border, badge = "#fff5f5", "#c0392b", "🥇 BEST"
            elif i == 1:
                bg, border, badge = "#f0f7ff", "#2980b9", "🥈 #2"
            elif i == 2:
                bg, border, badge = "#f5fff5", "#27ae60", "🥉 #3"
            else:
                bg, border, badge = "#fafafa", "#ddd", f"#{i+1}"
            st.markdown(
                f"""
                <div style="background:{bg};border-left:4px solid {border};
                    border-radius:8px;padding:12px 16px;margin-bottom:10px;">
                    <div style="font-size:11px;font-weight:700;color:{border};
                        text-transform:uppercase;letter-spacing:0.5px;margin-bottom:4px;">
                        {badge}
                    </div>
                    <div style="font-size:14px;font-weight:700;color:#111;margin-bottom:6px;">
                        {s['name']}
                    </div>
                    <div style="display:flex;gap:16px;">
                        <span style="font-size:13px;color:#555;">⏱ <b>{s['eta_min']} min</b></span>
                        <span style="font-size:13px;color:#555;">📍 {s['distance_km']} km</span>
                    </div>
                </div>
                """,
                unsafe_allow_html=True,
            )

        st.markdown("")
        if st.button("Proceed to Dispatch", type="primary", key="to_dispatch"):
            st.session_state.page = "dispatch"
            st.rerun()

    st.markdown("")
    if st.button("Back to Incident Form", key="back_incident"):
        st.session_state.page = "incident"
        st.rerun()


# ═══════════════════════════════════════════════════════════════════════════════
# PAGE 4 — DISPATCH CONFIRMATION
# ═══════════════════════════════════════════════════════════════════════════════
def page_dispatch():
    inc    = st.session_state.incident
    ranked = st.session_state.ranked
    best   = ranked[0]

    st.title("🚒  Dispatch Confirmation")
    st.markdown("### Review all details before confirming dispatch.")
    st.divider()

    st.error(
        f"DISPATCH ORDER  —  {best['name'].upper()}  —  "
        f"ETA: {best['eta_min']} MINUTES  —  "
        f"DISTANCE: {best['distance_km']} KM"
    )
    st.markdown("")

    d1, d2, d3, d4 = st.columns(4)
    d1.metric("Dispatched Station", best["name"])
    d2.metric("ETA",                f"{best['eta_min']} min")
    d3.metric("Distance",           f"{best['distance_km']} km")
    d4.metric("Traffic Factor",     f"{TRAFFIC.get(inc['hour'], 1.3):.2f}x")

    st.divider()
    col1, col2 = st.columns(2, gap="large")

    with col1:
        st.markdown("### Incident Details")
        st.markdown(f"**Incident ID:** {inc['id']}")
        st.markdown(f"**Area:** {inc['area']}")
        st.markdown(f"**Landmark:** {inc['landmark']}")
        st.markdown(f"**Type:** {inc['type']}")
        st.markdown(f"**Severity:** {inc['severity']}")
        st.markdown(f"**Reported At:** {inc['time']}")
        st.markdown(f"**Caller:** {inc['caller']}")
        st.markdown(f"**Phone:** {inc['phone']}")
        st.markdown(f"**Notes:** {inc['notes']}")

    with col2:
        st.markdown("### Dispatch Details")
        st.markdown(f"**Station:** {best['name']}")
        st.markdown(f"**ETA:** {best['eta_min']} minutes")
        st.markdown(f"**Distance:** {best['distance_km']} km")
        st.markdown(f"**Officer:** {st.session_state.officer}")
        st.markdown(f"**Control Room:** {st.session_state.room}")
        st.markdown(f"**Dispatch Time:** {datetime.now().strftime('%d %b %Y, %H:%M:%S')}")
        st.markdown("")
        st.markdown("**All Stations Evaluated:**")
        for i, s in enumerate(ranked):
            mark = "DISPATCHED" if i == 0 else f"#{i+1}"
            st.markdown(f"**{mark}** — {s['name']} — {s['eta_min']} min ({s['distance_km']} km)")

    st.divider()
    bc, cc = st.columns([1, 2])
    with bc:
        if st.button("Back to Analysis", key="back_analysis"):
            st.session_state.page = "analysis"
            st.rerun()
    with cc:
        if st.button("CONFIRM AND DISPATCH NOW", type="primary", key="confirm_dispatch"):
            st.session_state.dispatch_time = datetime.now()
            st.session_state.page          = "tracking"
            st.rerun()


# ═══════════════════════════════════════════════════════════════════════════════
# PAGE 5 — LIVE TRACKING
# ═══════════════════════════════════════════════════════════════════════════════
def page_tracking():
    inc     = st.session_state.incident
    ranked  = st.session_state.ranked
    best    = ranked[0]
    d_time  = st.session_state.dispatch_time
    elapsed = (datetime.now() - d_time).seconds / 60
    remain  = max(0.0, round(best["eta_min"] - elapsed, 1))
    prog    = min(1.0, elapsed / best["eta_min"])
    arrived = prog >= 1.0

    st.title("📡  Live Incident Tracking")
    st.markdown(
        f"### {inc['id']}  —  {inc['type']}  —  "
        f"Dispatched at {d_time.strftime('%H:%M:%S')}"
    )
    st.divider()

    if arrived:
        st.success("Fire Truck Has Arrived at the Incident Location!")
    else:
        st.warning(f"{best['name']} is En Route  —  {remain} minutes remaining")

    st.progress(prog, text=f"Route Progress: {int(prog * 100)}% complete")
    st.markdown("")

    k1, k2, k3, k4 = st.columns(4)
    k1.metric("Total ETA",    f"{best['eta_min']} min")
    k2.metric("Time Elapsed", f"{round(elapsed, 1)} min")
    k3.metric("Remaining",    f"{remain} min")
    k4.metric("Distance",     f"{best['distance_km']} km")

    st.divider()
    map_col, info_col = st.columns([1.6, 1], gap="large")

    with map_col:
        st.markdown("### Dispatch Route Map")
        m = folium.Map(
            location=[inc["lat"], inc["lon"]],
            zoom_start=13,
            tiles="CartoDB positron",
        )
        folium.Marker(
            location=[inc["lat"], inc["lon"]],
            tooltip="INCIDENT: " + inc["area"],
            popup="INCIDENT: " + inc["area"],
            icon=folium.Icon(color="red", icon="home"),
        ).add_to(m)
        folium.Marker(
            location=[best["lat"], best["lon"]],
            tooltip="DISPATCHED: " + best["name"],
            popup="DISPATCHED: " + best["name"] + " | ETA: " + str(best["eta_min"]) + " min",
            icon=folium.Icon(color="green", icon="star"),
        ).add_to(m)
        folium.PolyLine(
            locations=[[best["lat"], best["lon"]], [inc["lat"], inc["lon"]]],
            color="#00c853",
            weight=6,
            opacity=0.9,
        ).add_to(m)
        components.html(m._repr_html_(), height=460)

    with info_col:
        st.markdown("### Incident Log")
        st.markdown(f"**Incident ID:** {inc['id']}")
        st.markdown(f"**Type:** {inc['type']}")
        st.markdown(f"**Severity:** {inc['severity']}")
        st.markdown(f"**Area:** {inc['area']}")
        st.markdown(f"**Landmark:** {inc['landmark']}")
        st.markdown(f"**Station:** {best['name']}")
        st.markdown(f"**Officer:** {st.session_state.officer}")
        st.markdown(f"**Dispatched:** {d_time.strftime('%H:%M:%S')}")
        st.markdown(f"**Status:** {'Arrived' if arrived else 'En Route'}")
        st.markdown("")

        if st.button("Refresh Status", type="primary", key="refresh_btn"):
            st.rerun()

        if arrived:
            st.markdown("")
            if st.button("Close Incident and New Report", key="close_btn"):
                st.session_state.incident      = None
                st.session_state.ranked        = None
                st.session_state.dispatch_time = None
                st.session_state.page          = "incident"
                st.rerun()


# ── Router ────────────────────────────────────────────────────────────────────
if not st.session_state.logged_in:
    page_login()
else:
    p = st.session_state.page
    if   p == "incident": page_incident()
    elif p == "analysis": page_analysis()
    elif p == "dispatch": page_dispatch()
    elif p == "tracking": page_tracking()
