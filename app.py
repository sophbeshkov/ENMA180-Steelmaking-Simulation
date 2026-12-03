# python -m streamlit run app.py 
# to run this app 

import streamlit as st
import os

st.set_page_config(page_title="Steel Alloy Simulator", layout="wide", page_icon="⚙️")

st.markdown(
    """<style>
    div[data-testid="stMetric"] {
        background-color: rgba(128,128,128,0.08);
        border-radius: 10px;
        padding: 12px;
    }
    h1 { font-weight: 700; }
    div[data-testid="stVerticalBlockBorderWrapper"] {
        border-radius: 12px;
    }
    </style>""",
    unsafe_allow_html=True,
)

st.title("Steel Alloy Simulator")

ALLOYS = {
    "Plain carbon / structural steel": {
        "image": "images/plain_carbon.png",
        "properties": {"Hardness": "Low-Medium", "Ductility": "High", "Weldability": "Excellent"},
        "use": "Construction beams, rebar, general structural shapes",
        "structure_note": "A body-centered cubic (BCC) lattice of ferrite packs atoms loosely, "
                           "leaving room for dislocations to move easily. This is why plain carbon "
                           "steel is soft and ductile rather than hard. The lamellar pearlite that "
                           "forms alongside it adds some strength, but the dominant BCC ferrite keeps "
                           "the material easy to bend, weld, and shape into structural beams.",
    },
    "HSLA steel": {
        "image": "images/hsla.png",
        "properties": {"Hardness": "Medium", "Ductility": "Medium-High", "Weldability": "Good"},
        "use": "Car body panels, chassis members, bridges",
        "structure_note": "HSLA steel keeps the same BCC ferrite lattice as plain carbon steel, but "
                           "tiny niobium/vanadium/titanium precipitates pin the grain boundaries during "
                           "cooling, forcing much finer grains. Smaller grains mean more grain-boundary "
                           "area, which blocks dislocation movement more effectively, so the metal gets "
                           "stronger per unit weight without needing more carbon, which is exactly why "
                           "it is used where strength-to-weight ratio matters, like car bodies.",
    },
    "Austenitic stainless (304/316)": {
        "image": "images/austenitic_stainless.png",
        "properties": {"Hardness": "Medium", "Ductility": "High", "Weldability": "Good"},
        "use": "Kitchen sinks, surgical instruments, appliances",
        "structure_note": "Nickel and chromium stabilize the face-centered cubic (FCC) austenite "
                           "structure even at room temperature, instead of letting it revert to BCC "
                           "ferrite. FCC packs atoms more densely and has more slip systems, which "
                           "gives this alloy its excellent ductility and formability. The high "
                           "chromium content also forms a thin, continuous chromium-oxide layer on "
                           "the surface, which is the real source of its corrosion resistance — "
                           "exactly why it's trusted around food and in surgical settings.",
    },
    "Tool steel": {
        "image": "images/tool_steel.png",
        "properties": {"Hardness": "Very high", "Ductility": "Low", "Weldability": "Poor"},
        "use": "Drill bits, cutting tools, dies",
        "structure_note": "Rapid quenching traps carbon atoms inside what would otherwise be a BCC "
                           "cell, distorting it into a body-centered tetragonal (BCT) martensite "
                           "structure. That distortion creates enormous internal strain, which is what "
                           "makes martensite so hard — but the same strain also makes it brittle and "
                           "difficult to weld. That trade-off (extreme hardness, low ductility) is "
                           "exactly what you want in a cutting edge that must stay sharp under load.",
    },
    "Weathering steel (Corten)": {
        "image": "images/weathering.png",
        "properties": {"Hardness": "Low-Medium", "Ductility": "Medium", "Weldability": "Good"},
        "use": "Bridges, outdoor sculptures, unpainted structures",
        "structure_note": "The underlying BCC ferrite-pearlite structure is the same as plain carbon "
                           "steel, so mechanically it behaves similarly. What's different is chemical: "
                           "small amounts of copper, chromium, and phosphorus in solid solution cause "
                           "the surface rust layer to form a dense, adherent oxide (patina) instead of "
                           "flaking off like ordinary rust. That self-sealing patina is why it can be "
                           "left unpainted outdoors for decades because it slows deeper corrosion.",
    },
}

CRYSTAL_IMAGES = {
    "Plain carbon / structural steel": "images/crystal_bcc.png",
    "HSLA steel": "images/crystal_bcc.png",
    "Austenitic stainless (304/316)": "images/crystal_fcc.png",
    "Tool steel": "images/crystal_bct.png",
    "Weathering steel (Corten)": "images/crystal_bcc.png",
}

USE_IMAGES = {
    "Plain carbon / structural steel": "images/icon_ibeam.png",
    "HSLA steel": "images/icon_carbody.png",
    "Austenitic stainless (304/316)": "images/icon_sink.png",
    "Tool steel": "images/icon_drillbit.png",
    "Weathering steel (Corten)": "images/icon_bridge.png",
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
    "Surgical tools": {"carbon": 0.05, "manganese": 1.0, "nickel": 8.0, "chromium": 18.0, "copper": 0.0, "vanadium": 0.0},
    "Cutting tool": {"carbon": 1.0, "manganese": 0.3, "nickel": 0.0, "chromium": 4.0, "copper": 0.0, "vanadium": 0.2},
    "Outdoor structure": {"carbon": 0.1, "manganese": 0.5, "nickel": 0.0, "chromium": 0.5, "copper": 0.3, "vanadium": 0.0},
}

st.subheader("Start from a target application")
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

    total_alloying = carbon + manganese + nickel + chromium + copper + vanadium
    iron = 100.0 - total_alloying

    st.slider("Iron (%): fills the remainder automatically", 0.0, 100.0, max(iron, 0.0), disabled=True)

    if total_alloying > 100.0:
        st.error(
            f"These percentages add up to {total_alloying:.1f}%, which leaves no room for iron. "
            "No real steel can exist like this — lower one or more sliders."
        )

def find_implausible_combo(carbon, manganese, nickel, chromium, copper, vanadium):
    if chromium >= 10.5 and nickel >= 6 and carbon > 0.15:
        return (
            "Real austenitic stainless steels keep carbon below about 0.15% — carbon reacts with "
            "chromium to form chromium carbides, which strips chromium away from the protective "
            "oxide layer and destroys corrosion resistance. High chromium + high nickel + high "
            "carbon together is not a composition that exists as a commercial alloy."
        )
    if copper > 0.3 and chromium >= 10.5:
        return (
            "Copper's benefit (a stable, adherent rust patina) only matters in weathering steel, "
            "which relies on moderate chromium, not high chromium. Once chromium is high enough to "
            "form a passive stainless layer, the surface no longer rusts at all, so the copper's "
            "patina-forming role becomes irrelevant — this combination doesn't correspond to any "
            "real production alloy."
        )
    if vanadium > 0.2 and (nickel >= 6 or chromium >= 10.5):
        return (
            "Vanadium is used to refine grain size and form hard carbides in tool steels and HSLA "
            "steels, not in nickel/chromium stainless grades. Combining significant vanadium with "
            "high nickel or chromium doesn't match any standard commercial alloy family."
        )
    if manganese > 1.5 and (chromium >= 10.5 or nickel >= 6 or carbon >= 0.6):
        return (
            "Manganese above roughly 1.5% is typical of certain carbon or HSLA steels, but is not "
            "combined with high chromium/nickel stainless grades or high-carbon tool steels in "
            "standard alloy design — the alloying strategies don't overlap this way."
        )
    return None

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

with right:
    if total_alloying > 100.0:
        st.warning("Adjust the sliders to a valid composition to see a result.")
    else:
        result_name = match_alloy(carbon, manganese, nickel, chromium, copper, vanadium)
        result = ALLOYS[result_name]
        color = ALLOY_COLORS[result_name]

                implausible_reason = find_implausible_combo(carbon, manganese, nickel, chromium, copper, vanadium)
        if implausible_reason:
            st.warning(f"⚠️ Unrealistic combination: {implausible_reason}")

        st.markdown(
            f"""<div style="background-color:{color}20; border-left:6px solid {color};
            padding:12px 18px; border-radius:8px; margin-bottom:12px;">
            <span style="font-size:22px; font-weight:600; color:{color};">{result_name}</span>
            </div>""",
            unsafe_allow_html=True,
        )

        img_col, crystal_col = st.columns(2)
        with img_col:
            if os.path.exists(result["image"]):
                st.image(result["image"], caption="Microstructure", use_container_width=True)
            else:
                st.info("[Microstructure image coming soon]")
        with crystal_col:
            crystal_path = CRYSTAL_IMAGES[result_name]
            if os.path.exists(crystal_path):
                st.image(crystal_path, caption="Crystal structure", use_container_width=True)
            else:
                st.info("[Crystal structure image coming soon]")

        for property_name, property_value in result["properties"].items():
            st.metric(property_name, property_value)

        use_icon_col, use_text_col = st.columns([1, 3])
        with use_icon_col:
            use_path = USE_IMAGES[result_name]
            if os.path.exists(use_path):
                st.image(use_path, width=500)
            else:
                st.info("Icon coming soon")
        with use_text_col:
            st.success(f"Typical production use: {result['use']}")

        with st.container(border=True):
            st.markdown("**Why this structure gives it these properties**")
            st.write(result["structure_note"])