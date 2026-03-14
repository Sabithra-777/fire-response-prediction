# ── config.py ─────────────────────────────────────────────────────────────────
# Replace with your FREE OpenRouteService API key
# Sign up at: https://openrouteservice.org/dev/#/signup
ORS_API_KEY = "eyJvcmciOiI1YjNjZTM1OTc4NTExMTAwMDFjZjYyNDgiLCJpZCI6IjJmMTg4OWE3MzlkYTRlZWZiZTk1ODEyMTg2NzczODRkIiwiaCI6Im11cm11cjY0In0="

ORS_BASE_URL = "https://api.openrouteservice.org"

INCIDENT_TYPES = [
    "🔥 Building Fire",
    "🚗 Vehicle Fire",
    "🌲 Forest / Wildfire",
    "💥 Explosion",
    "☣️ Hazardous Material",
    "🏭 Industrial Fire",
    "🏠 Residential Fire",
    "⚡ Electrical Fire",
]

SEVERITY_LEVELS = {
    "🟢 Low":      {"color": "#4caf50", "priority": 1},
    "🟡 Medium":   {"color": "#ff9800", "priority": 2},
    "🔴 High":     {"color": "#f44336", "priority": 3},
    "🚨 Critical": {"color": "#b71c1c", "priority": 4},
}

APP_TITLE    = "FireDispatch Pro"
APP_SUBTITLE = "Emergency Fire Response Control System"
