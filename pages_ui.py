# ── pages_ui.py ───────────────────────────────────────────────────────────────
import streamlit as st
import folium
from streamlit_folium import st_folium
from datetime import datetime
import time
from config import INCIDENT_TYPES, SEVERITY_LEVELS, APP_TITLE
from utils import geocode_address, find_fire_stations, rank_stations, decode_polyline


# ═══════════════════════════════════════════════════════════════════════════════
# PAGE 1 — LOGIN
# ═══════════════════════════════════════════════════════════════════════════════
def page_login():
    st.markdown("""
    <div style="display:flex;flex-direction:column;align-items:center;
                justify-content:center;padding:60px 0 20px 0;">
        <div style="font-size:72px;">🔥</div>
        <h1 style="font-size:38px;font-weight:900;color:#b71c1c;
                   margin:10px 0 4px 0;letter-spacing:1px;">FireDispatch Pro</h1>
        <p style="color:#666;font-size:16px;margin:0;">
            Emergency Fire Response Control System
        </p>
    </div>
    """, unsafe_allow_html=True)

    col = st.columns([1, 1.2, 1])[1]
    with col:
        st.markdown("""
        <div style="background:white;border-radius:16px;padding:36px 32px;
                    box-shadow:0 4px 32px rgba(0,0,0,0.10);margin-top:10px;">
            <h3 style="text-align:center;color:#1a1a2e;margin-bottom:24px;
                       font-weight:800;">🔐 Control Room Login</h3>
        </div>
        """, unsafe_allow_html=True)

        with st.form("login_form"):
            officer = st.text_input("👮 Officer ID", placeholder="e.g. OFF-2024-001")
            password = st.text_input("🔑 Password", type="password", placeholder="Enter password")
            station_name = st.text_input("🏢 Control Room", placeholder="e.g. Chennai Central")
            submitted = st.form_submit_button("🚀 Enter Control Room", use_container_width=True)

            if submitted:
                if officer and password and station_name:
                    st.session_state.logged_in    = True
                    st.session_state.officer_id   = officer
                    st.session_state.control_room = station_name
                    st.session_state.login_time   = datetime.now().strftime("%d %b %Y, %H:%M")
                    st.rerun()
                else:
                    st.error("Please fill all fields.")

        st.markdown("""
        <p style="text-align:center;color:#aaa;font-size:12px;margin-top:16px;">
            Demo: any credentials work
        </p>
        """, unsafe_allow_html=True)


# ═══════════════════════════════════════════════════════════════════════════════
# PAGE 2 — NEW INCIDENT
# ═══════════════════════════════════════════════════════════════════════════════
def page_new_incident():
    _page_header("📋 New Incident Report", "Enter incident details to begin dispatch process")

    with st.form("incident_form"):
        col1, col2 = st.columns(2)

        with col1:
            st.markdown("#### 📍 Incident Location")
            address = st.text_input(
                "Full Address / Landmark",
                placeholder="e.g. Connaught Place, New Delhi",
            )
            city = st.text_input("City", placeholder="e.g. New Delhi")

            st.markdown("#### 🔥 Incident Details")
            inc_type  = st.selectbox("Incident Type", INCIDENT_TYPES)
            severity  = st.selectbox("Severity Level", list(SEVERITY_LEVELS.keys()))

        with col2:
            st.markdown("#### 📞 Caller Information")
            caller_name  = st.text_input("Caller Name", placeholder="Name of caller")
            caller_phone = st.text_input("Phone Number", placeholder="+91 XXXXX XXXXX")

            st.markdown("#### 📝 Additional Notes")
            notes = st.text_area(
                "Situation Description",
                placeholder="Describe the situation — number of people trapped, floor, etc.",
                height=120,
            )

        st.markdown("<br>", unsafe_allow_html=True)
        submitted = st.form_submit_button(
            "🔍 Find Nearest Fire Stations →",
            use_container_width=True,
        )

        if submitted:
            if not address or not city:
                st.error("Please enter the incident address and city.")
                return

            full_address = f"{address}, {city}"
            with st.spinner("📍 Locating incident address..."):
                location = geocode_address(full_address)

            if not location:
                st.error("Could not locate address. Please be more specific.")
                return

            st.session_state.incident = {
                "address":      full_address,
                "label":        location["label"],
                "lat":          location["lat"],
                "lon":          location["lon"],
                "type":         inc_type,
                "severity":     severity,
                "caller_name":  caller_name,
                "caller_phone": caller_phone,
                "notes":        notes,
                "time":         datetime.now().strftime("%d %b %Y, %H:%M:%S"),
                "id":           f"INC-{datetime.now().strftime('%Y%m%d%H%M%S')}",
            }
            st.session_state.page = "analysis"
            st.rerun()


# ═══════════════════════════════════════════════════════════════════════════════
# PAGE 3 — ROUTE ANALYSIS
# ═══════════════════════════════════════════════════════════════════════════════
def page_analysis():
    inc = st.session_state.incident
    _page_header(
        "🗺️ Route Analysis",
        f"Incident: {inc['id']}  ·  {inc['type']}  ·  {inc['severity']}",
    )

    # ── Incident summary strip ────────────────────────────────────────────────
    sev_color = SEVERITY_LEVELS[inc["severity"]]["color"]
    st.markdown(f"""
    <div style="background:white;border-radius:12px;padding:16px 24px;
                border-left:6px solid {sev_color};
                box-shadow:0 2px 12px rgba(0,0,0,0.07);margin-bottom:20px;
                display:flex;gap:40px;align-items:center;">
        <div><span style="color:#888;font-size:12px;font-weight:700;">📍 LOCATION</span>
             <div style="font-weight:800;color:#1a1a2e;font-size:15px;">{inc['label']}</div></div>
        <div><span style="color:#888;font-size:12px;font-weight:700;">🔥 TYPE</span>
             <div style="font-weight:800;color:#1a1a2e;font-size:15px;">{inc['type']}</div></div>
        <div><span style="color:#888;font-size:12px;font-weight:700;">⚠️ SEVERITY</span>
             <div style="font-weight:800;font-size:15px;color:{sev_color};">{inc['severity']}</div></div>
        <div><span style="color:#888;font-size:12px;font-weight:700;">🕐 TIME</span>
             <div style="font-weight:800;color:#1a1a2e;font-size:15px;">{inc['time']}</div></div>
    </div>
    """, unsafe_allow_html=True)

    # ── Find stations + routes ────────────────────────────────────────────────
    if "ranked_stations" not in st.session_state:
        with st.spinner("🔍 Finding nearby fire stations and calculating routes..."):
            stations = find_fire_stations(inc["lat"], inc["lon"])
            if not stations:
                st.error("No fire stations found nearby. Try a different location.")
                if st.button("← Back"):
                    st.session_state.page = "incident"
                    st.rerun()
                return
            ranked = rank_stations(stations, inc["lat"], inc["lon"])
            st.session_state.ranked_stations = ranked

    ranked = st.session_state.ranked_stations
    best   = ranked[0]

    # ── Map ───────────────────────────────────────────────────────────────────
    m = folium.Map(
        location=[inc["lat"], inc["lon"]],
        zoom_start=13,
        tiles="CartoDB positron",
    )

    # Incident marker
    folium.Marker(
        [inc["lat"], inc["lon"]],
        popup=f"<b>🔥 {inc['type']}</b><br>{inc['label']}",
        tooltip="🔥 Incident Location",
        icon=folium.Icon(color="red", icon="fire", prefix="fa"),
    ).add_to(m)

    route_colors = ["#00c853", "#ff9800", "#2196f3", "#9c27b0", "#607d8b",
                    "#795548", "#009688", "#ff5722", "#3f51b5", "#e91e63"]

    for i, s in enumerate(ranked):
        color = route_colors[i % len(route_colors)]
        is_best = i == 0

        # Station marker
        folium.Marker(
            [s["lat"], s["lon"]],
            popup=(
                f"<b>{'✅ ' if is_best else ''}{s['name']}</b><br>"
                f"ETA: <b>{s['duration_min']} min</b><br>"
                f"Distance: {s['distance_km']} km"
            ),
            tooltip=f"{'✅ ' if is_best else ''}#{i+1} {s['name']} — {s['duration_min']} min",
            icon=folium.Icon(
                color="green" if is_best else "blue",
                icon="truck",
                prefix="fa",
            ),
        ).add_to(m)

        # Route polyline
        if s.get("geometry"):
            coords = decode_polyline(s["geometry"])
            folium.PolyLine(
                coords,
                color=color,
                weight=5 if is_best else 3,
                opacity=0.9 if is_best else 0.5,
                tooltip=f"{s['name']} — {s['duration_min']} min",
                dash_array=None if is_best else "8",
            ).add_to(m)

    left, right = st.columns([1.6, 1])

    with left:
        st_folium(m, width=None, height=460, returned_objects=[])

    with right:
        st.markdown("#### 🏆 Stations Ranked by ETA")
        for i, s in enumerate(ranked):
            is_best = i == 0
            border  = "#00c853" if is_best else "#e0e0e0"
            bg      = "#f0fff4" if is_best else "white"
            badge   = "✅ BEST ROUTE" if is_best else f"#{i+1}"
            st.markdown(f"""
            <div style="background:{bg};border:2px solid {border};
                        border-radius:10px;padding:12px 16px;margin-bottom:10px;">
                <div style="display:flex;justify-content:space-between;align-items:center;">
                    <div>
                        <div style="font-weight:800;color:#1a1a2e;font-size:14px;">
                            {s['name']}
                        </div>
                        <div style="color:#888;font-size:12px;margin-top:2px;">
                            📍 {s['distance_km']} km road distance
                        </div>
                    </div>
                    <div style="text-align:right;">
                        <div style="font-size:22px;font-weight:900;
                                    color:{'#00c853' if is_best else '#e94560'};">
                            {s['duration_min']} min
                        </div>
                        <div style="font-size:10px;font-weight:700;
                                    color:{'#00c853' if is_best else '#aaa'};">
                            {badge}
                        </div>
                    </div>
                </div>
            </div>
            """, unsafe_allow_html=True)

        st.markdown("<br>", unsafe_allow_html=True)
        if st.button("🚒 Proceed to Dispatch →", use_container_width=True, type="primary"):
            st.session_state.page = "dispatch"
            st.rerun()

    if st.button("← Back to Incident Form"):
        del st.session_state["ranked_stations"]
        st.session_state.page = "incident"
        st.rerun()


# ═══════════════════════════════════════════════════════════════════════════════
# PAGE 4 — DISPATCH CONFIRMATION
# ═══════════════════════════════════════════════════════════════════════════════
def page_dispatch():
    inc    = st.session_state.incident
    ranked = st.session_state.ranked_stations
    best   = ranked[0]

    _page_header("🚒 Dispatch Confirmation", "Review and confirm dispatch order")

    sev_color = SEVERITY_LEVELS[inc["severity"]]["color"]

    # ── Big dispatch card ─────────────────────────────────────────────────────
    st.markdown(f"""
    <div style="background:linear-gradient(135deg,#b71c1c,#e94560);
                border-radius:16px;padding:32px 40px;
                box-shadow:0 6px 32px rgba(183,28,28,0.35);margin-bottom:24px;">
        <div style="display:flex;justify-content:space-between;align-items:center;">
            <div style="display:flex;align-items:center;gap:20px;">
                <div style="font-size:64px;">🚒</div>
                <div>
                    <div style="color:rgba(255,255,255,0.75);font-size:13px;
                                font-weight:700;text-transform:uppercase;
                                letter-spacing:2px;">Dispatching Station</div>
                    <div style="color:white;font-size:30px;font-weight:900;
                                line-height:1.1;">{best['name']}</div>
                    <div style="color:rgba(255,255,255,0.8);font-size:14px;
                                margin-top:6px;">
                        📍 {best['distance_km']} km  ·  Route optimized by ORS
                    </div>
                </div>
            </div>
            <div style="text-align:right;">
                <div style="color:white;font-size:64px;font-weight:900;
                            line-height:1;">{best['duration_min']}</div>
                <div style="color:rgba(255,255,255,0.8);font-size:16px;
                            font-weight:700;">minutes ETA</div>
            </div>
        </div>
    </div>
    """, unsafe_allow_html=True)

    # ── Summary grid ─────────────────────────────────────────────────────────
    col1, col2 = st.columns(2)

    with col1:
        st.markdown("#### 🔥 Incident Summary")
        _info_row("Incident ID",   inc["id"])
        _info_row("Location",      inc["label"])
        _info_row("Type",          inc["type"])
        _info_row("Severity",      inc["severity"])
        _info_row("Reported At",   inc["time"])
        _info_row("Caller",        inc.get("caller_name", "—"))
        _info_row("Phone",         inc.get("caller_phone", "—"))

    with col2:
        st.markdown("#### 🚒 Dispatch Summary")
        _info_row("Station",       best["name"])
        _info_row("ETA",           f"{best['duration_min']} minutes")
        _info_row("Road Distance", f"{best['distance_km']} km")
        _info_row("Officer",       st.session_state.officer_id)
        _info_row("Control Room",  st.session_state.control_room)
        _info_row("Dispatch Time", datetime.now().strftime("%d %b %Y, %H:%M:%S"))
        _info_row("Total Stations Found", str(len(ranked)))

    st.markdown("<br>", unsafe_allow_html=True)

    col_back, col_confirm = st.columns([1, 2])
    with col_back:
        if st.button("← Back to Analysis", use_container_width=True):
            st.session_state.page = "analysis"
            st.rerun()
    with col_confirm:
        if st.button("✅ CONFIRM DISPATCH", use_container_width=True, type="primary"):
            st.session_state.dispatch_time = datetime.now()
            st.session_state.page = "tracking"
            st.rerun()


# ═══════════════════════════════════════════════════════════════════════════════
# PAGE 5 — ACTIVE TRACKING
# ═══════════════════════════════════════════════════════════════════════════════
def page_tracking():
    inc    = st.session_state.incident
    ranked = st.session_state.ranked_stations
    best   = ranked[0]
    d_time = st.session_state.dispatch_time
    elapsed = (datetime.now() - d_time).seconds / 60
    remaining = max(0, round(best["duration_min"] - elapsed, 1))
    progress  = min(1.0, elapsed / best["duration_min"])
    arrived   = progress >= 1.0

    _page_header(
        "📡 Active Incident Tracking",
        f"{inc['id']}  ·  {inc['type']}  ·  Dispatched: {d_time.strftime('%H:%M:%S')}",
    )

    # ── Status banner ─────────────────────────────────────────────────────────
    if arrived:
        st.markdown("""
        <div style="background:linear-gradient(135deg,#1b5e20,#00c853);
                    border-radius:14px;padding:20px 32px;text-align:center;
                    box-shadow:0 4px 20px rgba(0,200,83,0.3);margin-bottom:20px;">
            <div style="font-size:36px;">✅</div>
            <div style="color:white;font-size:22px;font-weight:900;">
                Fire Truck Has Arrived at Incident Location
            </div>
        </div>
        """, unsafe_allow_html=True)
    else:
        st.markdown(f"""
        <div style="background:linear-gradient(135deg,#e65100,#ff9800);
                    border-radius:14px;padding:20px 32px;
                    box-shadow:0 4px 20px rgba(255,152,0,0.3);margin-bottom:20px;
                    display:flex;justify-content:space-between;align-items:center;">
            <div style="display:flex;align-items:center;gap:16px;">
                <div style="font-size:42px;">🚒</div>
                <div>
                    <div style="color:rgba(255,255,255,0.8);font-size:13px;
                                font-weight:700;text-transform:uppercase;">En Route</div>
                    <div style="color:white;font-size:22px;font-weight:900;">
                        {best['name']} → {inc['label'][:40]}
                    </div>
                </div>
            </div>
            <div style="text-align:right;">
                <div style="color:white;font-size:48px;font-weight:900;line-height:1;">
                    {remaining}
                </div>
                <div style="color:rgba(255,255,255,0.8);font-size:14px;font-weight:700;">
                    minutes remaining
                </div>
            </div>
        </div>
        """, unsafe_allow_html=True)

    # ── Progress bar ──────────────────────────────────────────────────────────
    st.markdown(f"""
    <div style="background:#f5f5f5;border-radius:8px;height:14px;
                overflow:hidden;margin-bottom:20px;">
        <div style="background:{'#00c853' if arrived else '#ff9800'};
                    height:100%;width:{int(progress*100)}%;
                    border-radius:8px;transition:width 0.5s;"></div>
    </div>
    <div style="display:flex;justify-content:space-between;
                font-size:12px;color:#888;margin-top:-14px;margin-bottom:20px;">
        <span>🚒 Dispatched</span>
        <span>{int(progress*100)}% complete</span>
        <span>🔥 Incident</span>
    </div>
    """, unsafe_allow_html=True)

    # ── KPI row ───────────────────────────────────────────────────────────────
    k1, k2, k3, k4 = st.columns(4)
    _kpi(k1, "⏱️ ETA",          f"{best['duration_min']} min", "Total response time")
    _kpi(k2, "⏳ Elapsed",       f"{round(elapsed,1)} min",    "Since dispatch")
    _kpi(k3, "🏁 Remaining",     f"{remaining} min",           "Estimated")
    _kpi(k4, "📍 Distance",      f"{best['distance_km']} km",  "Road distance")

    st.markdown("<br>", unsafe_allow_html=True)

    # ── Live map ──────────────────────────────────────────────────────────────
    left, right = st.columns([1.6, 1])

    with left:
        st.markdown("#### 🗺️ Live Route Map")
        m = folium.Map(
            location=[inc["lat"], inc["lon"]],
            zoom_start=13,
            tiles="CartoDB positron",
        )
        folium.Marker(
            [inc["lat"], inc["lon"]],
            tooltip="🔥 Incident",
            icon=folium.Icon(color="red", icon="fire", prefix="fa"),
        ).add_to(m)
        folium.Marker(
            [best["lat"], best["lon"]],
            tooltip=f"🚒 {best['name']}",
            icon=folium.Icon(color="green", icon="truck", prefix="fa"),
        ).add_to(m)
        if best.get("geometry"):
            from utils import decode_polyline
            coords = decode_polyline(best["geometry"])
            folium.PolyLine(
                coords, color="#00c853", weight=6, opacity=0.9,
            ).add_to(m)
        st_folium(m, width=None, height=400, returned_objects=[])

    with right:
        st.markdown("#### 📋 Incident Log")
        _info_row("Incident ID",    inc["id"])
        _info_row("Type",           inc["type"])
        _info_row("Severity",       inc["severity"])
        _info_row("Location",       inc["label"][:35] + "...")
        _info_row("Station",        best["name"])
        _info_row("Officer",        st.session_state.officer_id)
        _info_row("Dispatch Time",  d_time.strftime("%H:%M:%S"))
        _info_row("Status",         "✅ Arrived" if arrived else "🚒 En Route")

        st.markdown("<br>", unsafe_allow_html=True)
        if st.button("🔄 Refresh Status", use_container_width=True):
            st.rerun()

        if arrived:
            st.markdown("<br>", unsafe_allow_html=True)
            if st.button("✅ Close Incident & New Report",
                         use_container_width=True, type="primary"):
                for key in ["incident", "ranked_stations", "dispatch_time"]:
                    if key in st.session_state:
                        del st.session_state[key]
                st.session_state.page = "incident"
                st.rerun()


# ═══════════════════════════════════════════════════════════════════════════════
# HELPERS
# ═══════════════════════════════════════════════════════════════════════════════
def _page_header(title, subtitle):
    st.markdown(f"""
    <div style="background:linear-gradient(135deg,#1a1a2e,#16213e);
                border-radius:14px;padding:22px 28px;margin-bottom:24px;
                display:flex;align-items:center;gap:16px;">
        <div>
            <div style="color:white;font-size:24px;font-weight:900;
                        line-height:1.2;">{title}</div>
            <div style="color:rgba(255,255,255,0.6);font-size:13px;
                        margin-top:4px;">{subtitle}</div>
        </div>
    </div>
    """, unsafe_allow_html=True)


def _info_row(label, value):
    st.markdown(f"""
    <div style="display:flex;justify-content:space-between;padding:8px 0;
                border-bottom:1px solid #f0f0f0;">
        <span style="color:#888;font-size:13px;font-weight:600;">{label}</span>
        <span style="color:#1a1a2e;font-size:13px;font-weight:700;">{value}</span>
    </div>
    """, unsafe_allow_html=True)


def _kpi(col, label, value, sub):
    col.markdown(f"""
    <div style="background:white;border-radius:12px;padding:18px 20px;
                box-shadow:0 2px 12px rgba(0,0,0,0.07);
                border-top:4px solid #e94560;text-align:center;">
        <div style="font-size:11px;font-weight:700;color:#888;
                    text-transform:uppercase;letter-spacing:1px;">{label}</div>
        <div style="font-size:26px;font-weight:900;color:#1a1a2e;
                    margin:6px 0 2px 0;">{value}</div>
        <div style="font-size:11px;color:#aaa;">{sub}</div>
    </div>
    """, unsafe_allow_html=True)
