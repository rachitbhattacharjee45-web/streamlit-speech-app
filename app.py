# -------------------------
# Bio Pick Decomposer: Futuristic Sci-Fi Version
# -------------------------

from typing import Dict
import json, os
import streamlit as st
import speech_recognition as sr

# -------------------------
# Data: Expanded Biodegradable Materials
# -------------------------
DEFAULT_DB: Dict[str, Dict] = {
    "cellulose": {
        "type": "material",
        "aliases": ["paper substrate", "plant fiber", "cellulose substrate"],
        "description": "Cellulose is a plant-based polymer used as a biodegradable substrate. It decomposes easily in compost conditions.",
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
    "magnesium": {
        "type": "material",
        "aliases": ["mg", "magnesium metal"],
        "description": "Magnesium is a biodegradable metal used in transient electronics.",
        "safe_dismantle": [
            "Handle with gloves; avoid sparks.",
            "Separate from non-biodegradable electronics."
        ],
        "decomposition_steps": [
            "Dissolves in water slowly over weeks.",
            "Ensure small pieces for safe decomposition."
        ],
        "expected_time": "Weeks",
        "safety_notes": "Do not ingest or expose to flames during dismantle."
    },
    "zinc oxide": {
        "type": "material",
        "aliases": ["zno", "zinc oxide nanoparticles"],
        "description": "Zinc oxide is used in biodegradable sensors and coatings.",
        "safe_dismantle": [
            "Use gloves and mask.",
            "Avoid inhaling fine powders."
        ],
        "decomposition_steps": [
            "Biodegrades in soil over months.",
            "Can be washed safely into compost in minimal amounts."
        ],
        "expected_time": "Months",
        "safety_notes": "Avoid large-scale release; handle powders carefully."
    }
}

USER_DB_PATH = "bio_pick_user_db.json"

def load_user_db(path):
    if os.path.exists(path):
        try:
            with open(path, "r", encoding="utf-8") as f:
                return json.load(f)
        except:
            return {}
    return {}

def save_user_db(path, data):
    try:
        with open(path, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
    except Exception as e:
        st.error(f"Failed to save DB: {e}")

def build_master_db():
    db = {k.lower(): v for k, v in DEFAULT_DB.items()}
    user_db = load_user_db(USER_DB_PATH)
    for k, v in user_db.items():
        db[k.lower()] = v
    return db

def fuzzy_lookup(query, db, n=5):
    import difflib
    query = query.lower().strip()
    candidates = []
    for k, v in db.items():
        candidates.append(k)
        candidates.extend([a.lower() for a in v.get("aliases", [])])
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
    seen = set()
    matched_keys = [x for x in matched_keys if not (x in seen or seen.add(x))]
    best = matched_keys[0] if matched_keys else None
    return best, matched_keys

# -------------------------
# Streamlit Layout
# -------------------------
st.set_page_config(page_title="Bio Pick Decomposer", page_icon="🛰️", layout="wide")

# Futuristic CSS
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Orbitron:wght@400;700&display=swap');

body {
    background-color: #0b0e13;
    background-image: url('https://images.unsplash.com/photo-1612832021541-6f7f45abef15?ixlib=rb-4.0.3&auto=format&fit=crop&w=1950&q=80');
    background-size: cover;
    background-attachment: fixed;
    color: #00ffcc;
    font-family: 'Orbitron', sans-serif;
}

h1,h2,h3,h4 {color: #00ffcc;}

.stButton>button {
    background-color: #1e2a38;
    color: #00ffcc;
    border-radius: 10px;
    border: 1px solid #00ffcc;
    transition: all 0.3s ease;
}

.stButton>button:hover {
    background-color: #00ffcc;
    color: #0b0e13;
}

.stTextInput>div>input {
    background-color: #1e2a38;
    color: #00ffcc;
    border-radius: 5px;
    border: 1px solid #00ffcc;
}

.stExpanderHeader {
    background-color: rgba(0,255,204,0.1);
    border-left: 4px solid #00ffcc;
    border-radius: 5px;
    padding: 10px;
}

</style>
""", unsafe_allow_html=True)

st.title("🛰️ Bio Pick Decomposer")
st.markdown("Discover **safe dismantling & decomposition steps** for biodegradable electronics and materials.")

db = build_master_db()

# Input: Text or Audio
st.subheader("Search a Material or Product")
mode = st.radio("Input Mode:", ["Text", "Audio"])
query = ""

if mode == "Text":
    query = st.text_input("Enter material/product name (e.g., PLA, cellulose, silk sensor):")
elif mode == "Audio":
    st.info("Click 'Record' and speak the material name.")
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
# Display Info with Futuristic Cards
# -------------------------
if query:
    best_key, suggestions = fuzzy_lookup(query, db)
    if best_key:
        info = db[best_key]
        st.markdown(f"## {best_key.title()} — {info.get('type','')}")
        st.markdown(f"**Description:** {info.get('description','No description available.')}")
        st.markdown(f"**Expected Decomposition Time:** {info.get('expected_time','Varies')}")

        # Safety & Dismantle
        with st.expander("⚠️ Safety & Dismantling Guidelines", expanded=True):
            for i, s in enumerate(info.get("safe_dismantle", []),1):
                st.write(f"{i}. {s}")
            if info.get("safety_notes"):
                st.info(f"Safety Note: {info.get('safety_notes')}")

        # Decomposition steps
        with st.expander("🌱 Decomposition / Disposal Steps", expanded=True):
            for i, s in enumerate(info.get("decomposition_steps", []),1):
                st.write(f"{i}. {s}")

        # Related matches
        if suggestions:
            st.info("Related matches: " + ", ".join([s.title() for s in suggestions]))
    else:
        st.error("No match found. Try another name.")

# -------------------------
# User Contribution
# -------------------------
st.markdown("---")
st.header("🛠️ Contribute a Material/Product (Local)")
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
st.caption("Enhanced Bio Pick: Explore biodegradable electronics (cellulose, silk, PLA, magnesium, ZnO). Always follow local e-waste and composting rules.")
