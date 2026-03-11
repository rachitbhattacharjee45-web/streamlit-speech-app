import streamlit as st
import difflib

# ------------------------------------------------
# PAGE CONFIG
# ------------------------------------------------

st.set_page_config(
    page_title="BioPick AI Decomposer",
    page_icon="🛰️",
    layout="wide"
)

# ------------------------------------------------
# FUTURISTIC CSS
# ------------------------------------------------

st.markdown("""
<style>

@import url('https://fonts.googleapis.com/css2?family=Orbitron:wght@400;600&family=Inter:wght@300;400;500&display=swap');

html, body, [class*="css"] {
    font-family: 'Inter', sans-serif;
    background: radial-gradient(circle at top,#0f2027,#000814);
    color:#e0f7fa;
}

/* NAVBAR */

.navbar{
    display:flex;
    justify-content:space-between;
    align-items:center;
    padding:15px 40px;
    background:rgba(0,0,0,0.6);
    backdrop-filter:blur(12px);
    border-bottom:1px solid rgba(0,255,213,0.3);
}

.navbar h2{
    font-family:'Orbitron';
    color:#00ffd5;
}

/* HERO */

.hero{
    text-align:center;
    padding:60px 20px;
}

.hero h1{
    font-family:'Orbitron';
    font-size:3rem;
    color:#00ffd5;
    text-shadow:0 0 20px rgba(0,255,213,0.6);
}

.hero p{
    opacity:0.8;
}

/* CARDS */

.card{
    background:rgba(5,20,35,0.9);
    border-radius:18px;
    padding:30px;
    border:1px solid rgba(0,255,213,0.25);
    box-shadow:0 0 20px rgba(0,255,213,0.1);
}

/* STEPS */

.step{
    background:#02121d;
    padding:12px;
    margin:10px 0;
    border-left:4px solid #00ffd5;
    border-radius:8px;
}

/* FOOTER */

.footer{
    text-align:center;
    padding:30px;
    opacity:0.7;
}

</style>
""", unsafe_allow_html=True)

# ------------------------------------------------
# NAVBAR
# ------------------------------------------------

st.markdown("""
<div class="navbar">
<h2>🛰️ BioPick AI</h2>
<div>♻ Sustainability • 🌍 Environment • 🧪 Science</div>
</div>
""", unsafe_allow_html=True)

# ------------------------------------------------
# HERO
# ------------------------------------------------

st.markdown("""
<div class="hero">
<h1>Bio Pick Decomposer</h1>
<p>AI-Driven Sustainable Material Decomposition Engine</p>
<p><b>Industry Prototype for Smart Waste Management</b></p>
</div>
""", unsafe_allow_html=True)

# ------------------------------------------------
# MATERIAL DATABASE
# ------------------------------------------------

MATERIAL_DB = {

    "plastic": "non_biodegradable",
    "plastic bottle": "non_biodegradable",
    "pet": "non_biodegradable",

    "glass": "recyclable",

    "paper": "biodegradable",
    "cardboard": "biodegradable",

    "cotton": "biodegradable",

    "wood": "biodegradable",

    "metal": "recyclable",

    "aluminum": "recyclable",

    "battery": "hazardous",

    "electronic": "hazardous",

    "rubber": "non_biodegradable",

}

# ------------------------------------------------
# MATERIAL CLASSIFIER
# ------------------------------------------------

def classify_material(material):

    material = material.lower()

    if material in MATERIAL_DB:
        return MATERIAL_DB[material]

    matches = difflib.get_close_matches(material, MATERIAL_DB.keys(), n=1, cutoff=0.6)

    if matches:
        return MATERIAL_DB[matches[0]]

    return "unknown"

# ------------------------------------------------
# DECOMPOSITION ENGINE
# ------------------------------------------------

def generate_steps(material, category):

    base_steps = [

        f"Identify the composition of {material}.",

        f"Separate {material} from electronic, metallic, or hazardous components.",

        f"Clean the {material} to remove oils, chemicals, or contaminants.",

        f"Cut or break the {material} into smaller pieces to increase surface area."

    ]

    if category == "biodegradable":

        extra = [

            "Place material in a controlled compost environment.",

            "Maintain moisture, oxygen flow, and microbial activity.",

            "Allow bacteria and fungi to naturally decompose the material.",

            "Convert decomposed matter into organic soil nutrients.",

            "Use resulting compost for sustainable agriculture."

        ]

    elif category == "recyclable":

        extra = [

            "Transport the material to an authorized recycling facility.",

            "Sort and process the material using industrial recycling equipment.",

            "Re-melt or reform the material into reusable raw materials.",

            "Ensure recycling avoids environmental pollution."

        ]

    elif category == "hazardous":

        extra = [

            "Do NOT attempt household decomposition.",

            "Store material in sealed safe containers.",

            "Transport to certified hazardous waste disposal facility.",

            "Follow government environmental safety regulations."

        ]

    else:

        extra = [

            "Determine whether material is biodegradable or recyclable.",

            "Consult environmental waste guidelines.",

            "Send material to an appropriate waste processing facility.",

            "Prevent pollution and environmental contamination."

        ]

    steps = base_steps + extra

    return steps

# ------------------------------------------------
# USER INPUT SECTION
# ------------------------------------------------

col1, col2 = st.columns([1,1])

with col1:

    st.markdown('<div class="card">', unsafe_allow_html=True)

    material = st.text_input("Enter Material Name")

    analyze = st.button("Analyze Material")

    st.markdown('</div>', unsafe_allow_html=True)

with col2:

    st.markdown('<div class="card">', unsafe_allow_html=True)

    if analyze and material:

        category = classify_material(material)

        steps = generate_steps(material, category)

        st.subheader(f"Material Identified: {material}")

        st.write(f"**Classification:** {category.replace('_',' ').title()}")

        st.write("### AI Environmental Decomposition Report")

        for i, step in enumerate(steps,1):

            st.markdown(f'<div class="step"><b>Step {i}:</b> {step}</div>', unsafe_allow_html=True)

        st.success("Process generated following environmental safety guidelines.")

    elif analyze:

        st.error("Please enter a material.")

    else:

        st.write("Awaiting material input...")

    st.markdown('</div>', unsafe_allow_html=True)

# ------------------------------------------------
# PLATFORM IMPACT
# ------------------------------------------------

st.markdown("""
<br>
<div class="card">
<h3>🌍 Platform Impact</h3>

<ul>
<li>Educates citizens about safe waste disposal</li>
<li>Promotes environmentally safe decomposition</li>
<li>Reduces pollution and landfill waste</li>
<li>Supports sustainable recycling ecosystems</li>
</ul>

</div>
""", unsafe_allow_html=True)

# ------------------------------------------------
# FOOTER
# ------------------------------------------------

st.markdown("""
<div class="footer">

🌱 BioPick AI Environmental Intelligence Platform  
Designed for Sustainability • Education • Smart Waste Management

</div>
""", unsafe_allow_html=True)