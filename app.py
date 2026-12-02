import streamlit as st
import os

st.set_page_config(page_title="Steel Alloy Simulator", layout="wide")
st.markdown(
    """<style>
    div[data-testid="stMetric"] {
        background-color: rgba(128,128,128,0.08);
        border-radius: 10px;
        padding: 12px;
    }
    h1 { font-weight: 700; }
    </style>""",
    unsafe_allow_html=True,
)

st.title("Steel Alloy Simulator")

ALLOYS = {
    "Plain carbon / structural steel": {
        "image": "images/plain_carbon.png",
        "properties": {"Hardness": "Low-Medium", "Ductility": "High", "Weldability": "Excellent"},
        "use": "Construction beams, rebar, general structural shapes",
    },
    "HSLA steel": {
        "image": "images/hsla.png",
        "properties": {"Hardness": "Medium", "Ductility": "Medium-High", "Weldability": "Good"},
        "use": "Car body panels, chassis members, bridges",
    },
    "Austenitic stainless (304/316)": {
        "image": "images/austenitic_stainless.png",
        "properties": {"Hardness": "Medium", "Ductility": "High", "Weldability": "Good"},
        "use": "Kitchen sinks, surgical instruments, appliances",
    },
    "Tool steel": {
        "image": "images/tool_steel.png",
        "properties": {"Hardness": "Very high", "Ductility": "Low", "Weldability": "Poor"},
        "use": "Drill bits, cutting tools, dies",
    },
    "Weathering steel (Corten)": {
        "image": "images/weathering.png",
        "properties": {"Hardness": "Low-Medium", "Ductility": "Medium", "Weldability": "Good"},
        "use": "Bridges, outdoor sculptures, unpainted structures",
    },
}

ALLOY_COLORS = {
    "Plain carbon / structural steel": "#6B7280",
    "HSLA steel": "#2563EB",
    "Austenitic stainless (304/316)": "#0EA5E9",
    "Tool steel": "#DC2626",
    "Weathering steel (Corten)": "#B45309",
}

PRESETS = {
    "Custom": {"carbon": 0.2, "manganese": 0.5, "nickel": 0.0, "chromium": 0.0, "copper": 0.0, "vanadium": 0.0},
    "Construction beam": {"carbon": 0.2, "manganese": 0.6, "nickel": 0.0, "chromium": 0.0, "copper": 0.0, "vanadium": 0.0},
    "Car body panel": {"carbon": 0.1, "manganese": 1.0, "nickel": 0.0, "chromium": 0.0, "copper": 0.0, "vanadium": 0.1},
    "Kitchen sink": {"carbon": 0.05, "manganese": 1.0, "nickel": 8.0, "chromium": 18.0, "copper": 0.0, "vanadium": 0.0},
    "Cutting tool": {"carbon": 1.0, "manganese": 0.3, "nickel": 0.0, "chromium": 4.0, "copper": 0.0, "vanadium": 0.2},
    "Outdoor structure": {"carbon": 0.1, "manganese": 0.5, "nickel": 0.0, "chromium": 0.5, "copper": 0.3, "vanadium": 0.0},
}

st.subheader("Start from a target application (optional)")
preset_name = st.selectbox("Target use:", list(PRESETS.keys()))

if "active_preset" not in st.session_state:
    st.session_state.active_preset = preset_name
if preset_name != st.session_state.active_preset:
    st.session_state.active_preset = preset_name
    st.rerun()

defaults = PRESETS[st.session_state.active_preset]

left, right = st.columns([1, 1])

with left:
    st.subheader("Composition")
    carbon = st.slider("Carbon (%)", 0.0, 1.5, defaults["carbon"], step=0.05)
    manganese = st.slider("Manganese (%)", 0.0, 2.0, defaults["manganese"], step=0.1)
    nickel = st.slider("Nickel (%)", 0.0, 12.0, defaults["nickel"], step=0.5)
    chromium = st.slider("Chromium (%)", 0.0, 20.0, defaults["chromium"], step=0.5)
    copper = st.slider("Copper (%)", 0.0, 1.0, defaults["copper"], step=0.05)
    vanadium = st.slider("Vanadium (%)", 0.0, 0.5, defaults["vanadium"], step=0.05)

def match_alloy(carbon, manganese, nickel, chromium, copper, vanadium):
    if chromium >= 10.5 and nickel >= 6:
        return "Austenitic stainless (304/316)"
    elif carbon >= 0.6:
        return "Tool steel"
    elif copper > 0 and chromium < 10.5:
        return "Weathering steel (Corten)"
    elif carbon < 0.2 and vanadium > 0:
        return "HSLA steel"
    else:
        return "Plain carbon / structural steel"

result_name = match_alloy(carbon, manganese, nickel, chromium, copper, vanadium)
result = ALLOYS[result_name]

with right:
    color = ALLOY_COLORS[result_name]
    st.markdown(
        f"""<div style="background-color:{color}20; border-left:6px solid {color};
        padding:12px 18px; border-radius:8px; margin-bottom:12px;">
        <span style="font-size:22px; font-weight:600; color:{color};">{result_name}</span>
        </div>""",
        unsafe_allow_html=True,
    )
    st.markdown(f"**Color:** {ALLOY_COLORS.get(result_name, '#CCCCCC')}")
    if os.path.exists(result["image"]):
        st.image(result["image"], caption=result_name, use_container_width=True)
    else:
        st.info(f"[Image coming soon: {result_name}]")
    for property_name, property_value in result["properties"].items():
        st.metric(property_name, property_value)
    st.success(f"Typical production use: {result['use']}")

