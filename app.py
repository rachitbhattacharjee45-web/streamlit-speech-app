# -------------------------
# Bio Pick Decomposer Enhanced
# -------------------------

from typing import Dict, List, Tuple, Optional
import json, os, difflib
import streamlit as st
import pandas as pd
import numpy as np
import speech_recognition as sr

# -------------------------
# Data: Expanded Biodegradable Materials
# -------------------------
DEFAULT_DB: Dict[str, Dict] = {
    # Materials
    "cellulose": {
        "type": "material",
        "aliases": ["paper substrate", "plant fiber", "cellulose substrate"],
        "description": (
            "Cellulose is a plant-based polymer commonly used as a biodegradable "
            "substrate. It decomposes easily in compost conditions."
        ),
        "safe_dismantle": [
            "Separate non-biodegradable components (metal, solder).",
            "Remove electronic components containing heavy metals."
        ],
        "decomposition_steps": [
            "Home composting is possible (warm & moist pile).",
            "Shred cellulose for faster decomposition."
        ],
        "expected_time": "Weeks to months",
        "safety_notes": "Remove metals and electronics before composting."
    },
    "silk fibroin": {
        "type": "material",
        "aliases": ["silk", "silk protein", "fibroin"],
        "description": "Silk fibroin is biodegradable and biocompatible, used in transient electronics.",
        "safe_dismantle": [
            "Remove batteries and circuits.",
            "Cut away non-biodegradable connectors."
        ],
        "decomposition_steps": [
            "Silk degrades biologically in moist soil or compost.",
            "Shred silk for faster breakdown."
        ],
        "expected_time": "Weeks to a few months",
        "safety_notes": "Ensure no hazardous additives remain."
    },
    "polylactic acid": {
        "type": "material",
        "aliases": ["pla", "polylactic", "polylactide"],
        "description": "PLA is a compostable bioplastic from renewable resources.",
        "safe_dismantle": [
            "Remove electronic components and metals."
        ],
        "decomposition_steps": [
            "Industrial composting recommended.",
            "Mechanical recycling if industrial compost unavailable."
        ],
        "expected_time": "Months in industrial compost",
        "safety_notes": "Separate mixed-material products first."
    },
    # More materials can be added here for expansion
}

# Optional persistent local DB
USER_DB_PATH = "bio_pick_user_db.json"

# -------------------------
# Utility Functions
# -------------------------
def load_user_db(path: str) -> Dict[str, Dict]:
    if os.path.exists(path):
        try:
            with open(path, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception:
            return {}
    return {}

def save_user_db(path: str, data: Dict[str, Dict]) -> None:
    try:
        with open(path, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
    except Exception as e:
        st.error(f"Failed to save user DB: {e}")

def build_master_db() -> Dict[str, Dict]:
    user_db = load_user_db(USER_DB_PATH)
    master = {k.lower(): v for k, v in DEFAULT_DB.items()}
    for k, v in user_db.items():
        master[k.lower()] = v
    return master

def all_keys_and_aliases(db: Dict[str, Dict]) -> List[str]:
    keys = set()
    for k, v in db.items():
        keys.add(k)
        for a in v.get("aliases", []):
            keys.add(a.lower())
    return sorted(keys)

def fuzzy_lookup(query: str, db: Dict[str, Dict], n: int = 5) -> Tuple[Optional[str], List[str]]:
    if not query:
        return None, []
    query = query.lower().strip()
    candidates = all_keys_and_aliases(db)
    if query in db:
        return query, []
    if query in candidates:
        for k, v in db.items():
            if query == k or query in [a.lower() for a in v.get("aliases", [])]:
                return k, []
    matches = difflib.get_close_matches(query, candidates, n=n, cutoff=0.5)
    matched_keys = []
    for m in matches:
        if m in db:
            matched_keys.append(m)
        else:
            for k, v in db.items():
                if m in [a.lower() for a in v.get("aliases", [])]:
                    matched_keys.append(k)
                    break
    # dedupe
    seen = set()
    matched_keys = [x for x in matched_keys if not (x in seen or seen.add(x))]
    best = matched_keys[0] if matched_keys else None
    return best, matched_keys

# -------------------------
# Streamlit App
# -------------------------
st.set_page_config(
    page_title="Bio Pick Decomposer",
    page_icon="♻️",
    layout="wide"
)

# Custom styling (futuristic UI)
st.markdown("""
    <style>
    body {
        background-color: #0e1117;
        color: #e0e0e0;
        font-family: 'Segoe UI', sans-serif;
    }
    .stButton>button {
        background-color: #1f2a38;
        color: #ffffff;
    }
    .stTextInput>div>input {
        background-color: #1f2a38;
        color: #ffffff;
    }
    </style>
""", unsafe_allow_html=True)

st.title("♻️ Bio Pick Decomposer")
st.caption("Discover safe dismantling and decomposition steps for biodegradable materials and products.")

db = build_master_db()

# -------------------------
# Input: Text or Audio
# -------------------------
st.subheader("Search a Material or Product")

mode = st.radio("Input Mode:", ["Text", "Audio"])

query = ""
if mode == "Text":
    query = st.text_input("Enter name (e.g., PLA, cellulose, silk sensor):")
elif mode == "Audio":
    st.info("Click 'Record' and speak the name of the material/product.")
    if st.button("Record"):
        r = sr.Recognizer()
        with sr.Microphone() as source:
            st.info("Listening...")
            audio = r.listen(source, timeout=5)
            try:
                query = r.recognize_google(audio)
                st.success(f"You said: {query}")
            except Exception as e:
                st.error(f"Could not understand audio: {e}")

# -------------------------
# Search and Display Info
# -------------------------
if query:
    best_key, suggestions = fuzzy_lookup(query, db)
    if best_key:
        info = db[best_key]
        # Header card
        st.markdown(f"### {best_key.title()} — {info.get('type','')}")
        col1, col2 = st.columns([2, 1])
        with col1:
            st.write(info.get("description", "No description available."))
        with col2:
            st.markdown("**Quick Facts**")
            st.write(f"- Expected decomposition: **{info.get('expected_time','Varies')}**")
            st.write(f"- Type: **{info.get('type','Unknown').title()}**")
            if "safety_notes" in info:
                st.write(f"- Safety: {info.get('safety_notes')}")
        st.markdown("---")
        # Dismantle steps
        st.subheader("🔧 Safe Dismantling Steps")
        for i, s in enumerate(info.get("safe_dismantle", []), 1):
            st.write(f"**{i}.** {s}")
        # Decomposition steps
        st.subheader("🌱 Decomposition / Disposal Steps")
        for i, s in enumerate(info.get("decomposition_steps", []), 1):
            st.write(f"**{i}.** {s}")
        # Related suggestions
        if suggestions:
            st.info("Related matches: " + ", ".join([s.title() for s in suggestions]))
    else:
        st.error("No match found. Try another name.")

# -------------------------
# User Contribution (Local)
# -------------------------
st.markdown("---")
st.header("Contribute a Material/Product Entry (Local)")
with st.expander("Add or Update Entry"):
    name_input = st.text_input("Material / Product Name", key="add_name")
    typ = st.selectbox("Type", ["material", "product"], key="add_type")
    desc = st.text_area("Short Description", key="add_desc")
    aliases_raw = st.text_input("Aliases (comma separated)", key="add_aliases")
    dismantle_raw = st.text_area("Safe Dismantle Steps (one per line)", key="add_dismantle")
    decomp_raw = st.text_area("Decomposition Steps (one per line)", key="add_decomp")
    expected_time = st.text_input("Expected Decomposition Time", key="add_expected")
    safety_notes = st.text_area("Safety / Environmental Notes", key="add_safety")
    if st.button("Save Entry Locally"):
        if not name_input.strip():
            st.error("Provide a name for the entry.")
        else:
            user_db = load_user_db(USER_DB_PATH)
            key = name_input.strip().lower()
            user_db[key] = {
                "type": typ,
                "description": desc.strip() or "No description provided.",
                "aliases": [a.strip() for a in aliases_raw.split(",") if a.strip()],
                "safe_dismantle": [s.strip() for s in dismantle_raw.splitlines() if s.strip()],
                "decomposition_steps": [s.strip() for s in decomp_raw.splitlines() if s.strip()],
                "expected_time": expected_time.strip() or "Varies",
                "safety_notes": safety_notes.strip()
            }
            save_user_db(USER_DB_PATH, user_db)
            st.success(f"Saved '{name_input}' to local DB.")

# Footer
st.markdown("---")
st.caption("Enhanced Bio Pick: Explore biodegradable electronics (cellulose, silk, PLA). Always follow local e-waste and composting rules.")
