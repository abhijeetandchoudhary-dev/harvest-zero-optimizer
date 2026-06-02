# ============================================================
# 🍱 ECO-MESS: COLLEGE CANTEEN WASTAGE PREDICTOR & OPTIMIZER
# Developed by: Sabilah Sathak | B.Tech AI & DS
# ============================================================

import streamlit as st
import pandas as pd
import numpy as np
import joblib
import os
import matplotlib.pyplot as plt
import seaborn as sns

# --- PAGE SETUP & TAB ICON ---
st.set_page_config(
    page_title="Eco-Mess | Food Wastage Prediction & Optimization",
    page_icon="🍲",
    layout="wide",
    initial_sidebar_state="expanded"
)

# --- EMBEDDED CANTEEN DESIGN SYSTEM (CUSTOM CSS) ---
# Enforces a warm, live canteen setup feel using a glazed high-resolution university dining hall background.
# Wildcard overrides are scoped carefully to keep all widgets highly visible and crisp.
st.markdown(
    """
    <style>
    /* Google Fonts Integration */
    @import url('https://fonts.googleapis.com/css2?family=Dosis:wght@500;600;700;800&family=Playfair+Display:ital,wght@0,600;0,700;0,800;1,400;1,600&family=Plus+Jakarta+Sans:wght@400;500;600;700;800&display=swap');
    
    /* Core Layout Styles - Glazed Live Canteen Cafeteria Background */
    .stApp {
        background: linear-gradient(rgba(250, 248, 245, 0.91), rgba(250, 248, 245, 0.91)), 
                    url('https://images.unsplash.com/photo-1517248135467-4c7edcad34c4?auto=format&fit=crop&w=1920&q=80') !important;
        background-size: cover !important;
        background-position: center !important;
        background-attachment: fixed !important;
    }
    
    /* FORCE HIGHEST LEGIBILITY & CONTRAST ON LIGHT BACKGROUNDS */
    /* Target main block container to prevent white-on-white text */
    div.block-container p, 
    div.block-container span, 
    div.block-container li, 
    div.block-container label, 
    div.block-container h1, 
    div.block-container h2, 
    div.block-container h3, 
    div.block-container h4, 
    div.block-container h5, 
    div.block-container h6 {
        color: #111111 !important; /* Strong charcoal for body elements */
        font-family: 'Plus Jakarta Sans', sans-serif !important;
    }
    
    /* Headers - Styled with a beautiful, rich mahogany color for canteen vibes */
    div.block-container h1, 
    div.block-container h2, 
    div.block-container h3, 
    div.block-container .content-heading {
        color: #3e2723 !important; /* Rich Dark Brown mahogany */
        font-family: 'Dosis', sans-serif !important;
        font-weight: 800 !important;
    }
    
    /* SPECIFIC FORCE: Chalkboard Header must remain CRISP WHITE */
    .chalkboard-header h1,
    div.block-container .chalkboard-header h1,
    .chalkboard-header p,
    div.block-container .chalkboard-header p {
        color: #ffffff !important;
    }
    
    /* Widget Labels (Dropdowns, sliders, number inputs) */
    div[data-testid="stWidgetLabel"] p, 
    label[data-testid="stWidgetLabel"] {
        color: #1a3a22 !important; /* Bright, bold forest green */
        font-weight: 800 !important;
        font-size: 1.05rem !important;
        font-family: 'Dosis', sans-serif !important;
        letter-spacing: 0.5px;
    }
    
    /* Dropdown selected option text legibility */
    div[data-baseweb="select"] div {
        color: #111111 !important; /* Crisp high-contrast charcoal */
        font-weight: 700 !important;
    }
    
    /* Slider numbers and tick marks */
    div[data-testid="stSliderTick"] {
        color: #111111 !important;
        font-weight: 700 !important;
    }
    .stSlider div {
        color: #111111 !important;
        font-weight: 700 !important;
    }
    
    /* Number input value text */
    input[type="number"] {
        color: #111111 !important;
        font-weight: 700 !important;
    }
    
    /* Elegant Custom Cards */
    .custom-card {
        background-color: #ffffff !important;
        border: 2px solid #e8dfd8 !important;
        border-radius: 16px !important;
        padding: 24px !important;
        box-shadow: 0 6px 15px rgba(93, 64, 55, 0.03) !important;
        margin-bottom: 20px !important;
    }
    
    .custom-card h4 {
        font-family: 'Dosis', sans-serif !important;
        font-weight: 800 !important;
        color: #5d4037 !important;
        font-size: 1.3rem !important;
        border-bottom: 2px dashed #e8dfd8 !important;
        padding-bottom: 8px !important;
        margin-top: 0 !important;
        margin-bottom: 15px !important;
    }
    
    /* Blackboard Menu Card */
    .blackboard-menu {
        background: linear-gradient(135deg, #1b3824 0%, #112517 100%) !important;
        border-radius: 16px !important;
        padding: 22px !important;
        box-shadow: 0 8px 25px rgba(27, 56, 36, 0.12) !important;
        border-left: 6px solid #d4a373 !important;
        border-top: 2px solid #2e6f40 !important;
        border-right: 2px solid #2e6f40 !important;
        border-bottom: 2px solid #2e6f40 !important;
        margin-bottom: 20px !important;
    }
    
    .blackboard-menu .menu-title {
        font-family: 'Dosis', sans-serif !important;
        text-transform: uppercase !important;
        letter-spacing: 2px !important;
        font-size: 0.9rem !important;
        color: #ffd54f !important; /* Bright Gold blackboard chalk */
        font-weight: 700 !important;
        margin-bottom: 5px !important;
    }
    
    .blackboard-menu .menu-dish {
        font-family: 'Playfair Display', Georgia, serif !important;
        font-size: 1.45rem !important;
        font-style: italic !important;
        color: #ffffff !important; /* Pure chalk-white */
        line-height: 1.4 !important;
        font-weight: 600 !important;
    }
    
    /* Custom KPI Panels */
    .metric-panel {
        background-color: #ffffff !important;
        border-radius: 16px !important;
        padding: 20px !important;
        border: 2px solid #e8dfd8 !important;
        border-left: 6px solid #2e6f40 !important;
        box-shadow: 0 5px 12px rgba(0,0,0,0.01) !important;
        text-align: center !important;
    }
    
    .metric-panel .panel-title {
        font-family: 'Dosis', sans-serif !important;
        font-size: 0.95rem !important;
        text-transform: uppercase !important;
        letter-spacing: 1px !important;
        color: #4e342e !important; /* Deep Mahogany */
        font-weight: 800 !important;
    }
    
    .metric-panel .panel-value {
        font-family: 'Playfair Display', serif !important;
        font-size: 1.95rem !important;
        font-weight: 800 !important;
        color: #b23b3b !important; /* Bright crimson */
        margin-top: 5px !important;
    }
    
    .metric-panel .panel-sub {
        font-family: 'Plus Jakarta Sans', sans-serif !important;
        font-size: 0.85rem !important;
        color: #2e7d32 !important; /* Bright forest green */
        font-weight: 700 !important;
        margin-top: 4px !important;
    }
    
    /* Styled Recommendation Box */
    .rec-box {
        background-color: #fdfbf7 !important;
        border-radius: 12px !important;
        padding: 18px !important;
        border: 2px solid #f2e3cd !important;
        border-left: 6px solid #d4a373 !important;
        margin-top: 15px !important;
    }
    
    .rec-box, .rec-box *, .rec-box h5, .rec-box p, .rec-box span, .rec-box strong {
        color: #3e2723 !important; /* Mahogany legibility */
        font-weight: 500;
    }
    
    .rec-box h5 {
        font-weight: 800 !important;
    }
    
    /* Chalkboard Header */
    .chalkboard-header {
        background: #252525;
        border: 10px solid #5d4037;
        border-radius: 12px;
        padding: 25px;
        box-shadow: 0 10px 25px rgba(0,0,0,0.15);
        text-align: center;
        margin-bottom: 30px;
    }
    
    .chalkboard-header h1 {
        color: #ffffff !important;
        font-family: 'Playfair Display', Georgia, serif !important;
        font-weight: 800 !important;
        font-size: 2.8rem !important;
        margin: 0 !important;
        text-shadow: 2px 2px 4px rgba(0,0,0,0.4);
    }
    
    .chalkboard-header p {
        color: #ffffff !important; /* Pure White subtitle */
        font-family: 'Dosis', sans-serif !important;
        font-size: 1.1rem !important;
        margin: 8px 0 0 0 !important;
        text-transform: uppercase !important;
        letter-spacing: 4px !important;
        font-weight: 700 !important;
    }
    
    /* Elegant Tabs Styling */
    button[data-baseweb="tab"] p {
        font-family: 'Dosis', sans-serif !important;
        font-weight: 800 !important;
        color: #5d4037 !important; /* Dark brown tab text */
        font-size: 1.1rem !important;
        letter-spacing: 0.5px !important;
    }
    
    button[data-baseweb="tab"][aria-selected="true"] p {
        color: #2e7d32 !important; /* Vibrant active green */
        font-size: 1.15rem !important;
    }
    
    /* Buttons Customization */
    div.stButton > button:first-child {
        background: linear-gradient(135deg, #2e6f40 0%, #1b3824 100%) !important;
        color: white !important;
        border: none !important;
        padding: 0.75rem 2rem !important;
        border-radius: 30px !important;
        font-weight: 700 !important;
        font-family: 'Dosis', sans-serif !important;
        font-size: 1.1rem !important;
        letter-spacing: 1px !important;
        box-shadow: 0 5px 15px rgba(46, 111, 64, 0.25) !important;
        transition: all 0.3s ease !important;
        width: 100%;
        margin-top: 10px;
    }
    
    div.stButton > button:first-child:hover {
        transform: translateY(-2px) !important;
        box-shadow: 0 8px 22px rgba(46, 111, 64, 0.4) !important;
    }
    
    /* Footer branding */
    .footer-text {
        text-align: center !important;
        color: #5d4037 !important;
        font-size: 0.95rem !important;
        margin-top: 40px !important;
        padding-top: 20px !important;
        border-top: 2px dashed #e8dfd8 !important;
        font-family: 'Dosis', sans-serif !important;
        font-weight: 700 !important;
    }
    </style>
    """,
    unsafe_allow_html=True
)

# --- LOAD TRAINED MODEL ---
@st.cache_resource
def load_prediction_model():
    if os.path.exists('food_wastage_model.pkl'):
        return joblib.load('food_wastage_model.pkl')
    return None

model = load_prediction_model()

# --- LOAD HISTORICAL DATA ---
@st.cache_data
def load_historical_data():
    if os.path.exists('food_wastage.csv'):
        return pd.read_csv('food_wastage.csv')
    return None

df_historical = load_historical_data()

# --- COLLEGE MENU DATA ---
MENU_DATA = {
    "Monday": {
        "Breakfast": "Pongal + Idly + Medu Vada + Sambar",
        "Lunch": "Chicken-65 + Rice + Rasam + Kootu",
        "Dinner": "Chapathi + Paneer Masala + Variety Rice"
    },
    "Tuesday": {
        "Breakfast": "Dosa + Semiya + Chutney",
        "Lunch": "Fish Fry + Rice + Rasam + Veg Curry",
        "Dinner": "Idiyappam + Chicken Gravy + Veg Gravy"
    },
    "Wednesday": {
        "Breakfast": "Poori + Channa Masala + Upma",
        "Lunch": "Mutton Chettinad + Ghee Rice + Rasam",
        "Dinner": "White Sauce Pasta + Chapathi + Dal"
    },
    "Thursday": {
        "Breakfast": "Dosa + Rava Kitchadi + Tomato Thokku",
        "Lunch": "Pepper Chicken + Dalcha + Rasam",
        "Dinner": "Dosa + Mixed Veg Gravy + Mint Rice"
    },
    "Friday": {
        "Breakfast": "Idly + Kadalai Kari + Semiya",
        "Lunch": "Egg Roast + Rice + Moor Kulambu",
        "Dinner": "Veg Biryani + Chapathi + Raitha"
    },
    "Saturday": {
        "Breakfast": "Sweet Pongal + Dosa + Medu Vada",
        "Lunch": "Chilly Chicken + Veg Dalcha + Rasam",
        "Dinner": "Parotta + Chicken Gravy + Variety Rice"
    },
    "Sunday": {
        "Breakfast": "French Toast + Omelette + Idly",
        "Lunch": "Mushroom Gravy + Rice + Payasam",
        "Dinner": "Dosa + Sambar + Chutney"
    }
}

# --- BUG-FREE EXACT CATEGORICAL LABEL ENCODINGS ---
DAY_MAP = {
    'Friday': 0, 'Monday': 1, 'Saturday': 2, 'Sunday': 3, 
    'Thursday': 4, 'Tuesday': 5, 'Wednesday': 6
}
WEATHER_MAP = {'Cloudy': 0, 'Rainy': 1, 'Sunny': 2}
MEAL_MAP = {'Breakfast': 0, 'Dinner': 1, 'Lunch': 2}

# --- CHALKBOARD HEADER COMPONENT ---
chalkboard_header_html = """<div class='chalkboard-header' style='background: #252525; border: 8px solid #5d4037; border-radius: 12px; padding: 20px; box-shadow: 0 8px 20px rgba(0,0,0,0.12); text-align: center; margin-bottom: 25px;'>
<h1 style='color: #ffffff !important; font-family: "Playfair Display", Georgia, serif; font-weight: 800; font-size: 2.6rem; margin: 0; text-shadow: 2px 2px 4px rgba(0,0,0,0.3);'>🎓 College Mess Eco-Optimizer</h1>
<p style='color: #ffffff !important; font-family: "Dosis", sans-serif; font-size: 1.05rem; margin: 6px 0 0 0; text-transform: uppercase; letter-spacing: 3px; font-weight: 700;'>🥄 Sabilah's Canteen Prediction & Simulation Playground 🍴</p>
</div>"""
st.markdown(chalkboard_header_html, unsafe_allow_html=True)

# Sidebar Branding
st.sidebar.markdown(
    """
    <div style='text-align: center; padding: 15px; background: linear-gradient(135deg, #1b3824 0%, #112517 100%); border-radius: 12px; margin-bottom: 25px; border-left: 6px solid #d4a373;'>
        <h2 style='color: white; margin: 0; font-family: "Dosis", sans-serif; font-size: 1.6rem; font-weight:700;'>🌿 Eco-Mess</h2>
        <p style='color: #d4a373; font-family: "Dosis", sans-serif; font-size: 0.85rem; margin: 5px 0 0 0; text-transform:uppercase; letter-spacing:1px;'>Canteen Optimization</p>
    </div>
    """,
    unsafe_allow_html=True
)

st.sidebar.markdown("### 🍽️ Canteen Rules")
st.sidebar.info(
    "Eco-Mess assists university dining halls in dynamically anticipating food demand. By aligning kitchen preparation with attendee levels, weather variables, and day-of-week preferences, we mitigate food loss, save money, and cut down carbon footprints."
)

st.sidebar.markdown("### 💡 Environmental Standard")
st.sidebar.write("🌿 **1 kg Food Waste** = **2.50 kg CO₂** equivalent emitted.")
st.sidebar.write("🍱 **1 Served Meal** = **0.35 kg** of food.")
st.sidebar.write("💰 **Average Cost** = **₹100 / kg** of cooked dishes.")

# Main Navigation Tabs
tab_predict, tab_simulator, tab_analytics = st.tabs([
    "🥣 Canteen Simulation Playground",
    "📊 What-If Optimization Simulator",
    "📈 Mess Analytics & Historical Insights"
])

# ============================================================
# TAB 1: CANTEEN SIMULATION PLAYGROUND (PREDICTIONS)
# ============================================================
with tab_predict:
    st.markdown("<h3 class='content-heading'>🍽️ Canteen Preparation & Wastage Estimator</h3>", unsafe_allow_html=True)
    st.write("Modify the kitchen parameters below to simulate canteen attendance and see the food wastage impact right on the plate!")
    
    # Input widgets layout
    col_inputs, col_menu = st.columns([7, 5])
    
    with col_inputs:
        st.markdown("<div class='custom-card'>", unsafe_allow_html=True)
        st.markdown("<h4>📋 Configure Simulated Meal</h4>", unsafe_allow_html=True)
        
        c1, c2 = st.columns(2)
        with c1:
            day = st.selectbox("Select Day of Week", list(DAY_MAP.keys()), index=1)
            weather = st.selectbox("Current Weather Condition", list(WEATHER_MAP.keys()), index=2)
            meal_type = st.selectbox("Meal Category", list(MEAL_MAP.keys()), index=2)
        with c2:
            attendance = st.slider("Expected Attendance (Students)", min_value=300, max_value=500, value=450, step=5)
            cooked_qty = st.number_input("Cooked Quantity Prepared (kg)", min_value=50.0, max_value=150.0, value=92.5, step=0.5)
            
        st.markdown("</div>", unsafe_allow_html=True)

    with col_menu:
        # Blackboard menu card
        selected_menu = MENU_DATA[day][meal_type]
        st.markdown(
            f"""
            <div class='blackboard-menu'>
                <div class='menu-title'>🍽️ Chalkboard Special - {day} {meal_type}</div>
                <div class='menu-dish'>"{selected_menu}"</div>
            </div>
            """, 
            unsafe_allow_html=True
        )
        
        # WEATHER FORECAST CARD - Styled strictly in pure high-contrast HTML/CSS for absolute visibility
        weather_tips_html = {
            "Sunny": """<div class='custom-card' style='border-left: 6px solid #ffb300; padding: 15px; background-color: #fffde7;'><span style='color: #e65100 !important; font-family: "Plus Jakarta Sans", sans-serif; font-weight: 800; font-size: 0.95rem; line-height: 1.45;'>☀️ <strong>Sunny Forecast Alert</strong>: Sunny conditions attract maximum student attendance (450-500) to <strong>Sabilah's Mess</strong>. Wastage rates are standard, but watch portion sizes closely to ensure zero leftovers!</span></div>""",
            "Cloudy": """<div class='custom-card' style='border-left: 6px solid #90a4ae; padding: 15px; background-color: #f5f7f8;'><span style='color: #263238 !important; font-family: "Plus Jakarta Sans", sans-serif; font-weight: 800; font-size: 0.95rem; line-height: 1.45;'>☁️ <strong>Cloudy Forecast Alert</strong>: Cloudy weather causes mild student dropout at <strong>Sabilah's Mess</strong>. Typical attendance averages between 420-460. Keep cooking volume stable.</span></div>""",
            "Rainy": """<div class='custom-card' style='border-left: 6px solid #1e88e5; padding: 15px; background-color: #e3f2fd;'><span style='color: #0d47a1 !important; font-family: "Plus Jakarta Sans", sans-serif; font-weight: 800; font-size: 0.95rem; line-height: 1.45;'>🌧️ <strong>Rainy Forecast Alert</strong>: Rainy conditions see a sharp decline in <strong>Sabilah's Mess</strong> attendees (350-420). Lower cooked targets are strongly advised to protect kitchen materials!</span></div>"""
        }
        st.markdown(weather_tips_html[weather], unsafe_allow_html=True)

    # PREDICT AND ANALYZE ACTION
    if model is not None:
        input_data = pd.DataFrame({
            'Day_enc': [DAY_MAP[day]],
            'Weather_enc': [WEATHER_MAP[weather]],
            'Meal_enc': [MEAL_MAP[meal_type]],
            'Attendance': [attendance],
            'Cooked_Qty(kg)': [cooked_qty]
        })
        
        predicted_waste = float(model.predict(input_data)[0])
        if predicted_waste < 0:
            predicted_waste = 0.0
            
        meals_lost = int(predicted_waste / 0.35)
        co2_equivalent = predicted_waste * 2.5
        financial_loss = predicted_waste * 100
        waste_percentage = (predicted_waste / cooked_qty) * 100 if cooked_qty > 0 else 0
        
        # CUSTOM CREATIVE CANTEEN TRAY & PLATE COMPONENT (Zero-indents flush left to prevent raw HTML code-block rendering)
        st.markdown("### 🍱 Live Culinary Impact Report")
        
        canteen_tray_html = f"""<div style='background-color: #f7eede; border: 12px solid #8d6e63; border-radius: 24px; padding: 30px; box-shadow: 0 15px 35px rgba(0,0,0,0.1); margin-top: 10px; margin-bottom: 25px; position: relative;'>
<div style='position: absolute; top: -16px; left: 50%; transform: translateX(-50%); background-color: #8d6e63; color: white !important; padding: 3px 25px; border-radius: 12px; font-family: "Dosis", sans-serif; font-size: 0.8rem; text-transform: uppercase; font-weight: 700; letter-spacing: 2px; box-shadow: 0 4px 8px rgba(0,0,0,0.1); border: 2px solid #f7eede;'>🍱 Sabilah's Campus Canteen Tray</div>
<div style='display: flex; align-items: center; justify-content: center; gap: 40px; flex-wrap: wrap;'>
<div style='display: flex; flex-direction: column; align-items: center; justify-content: center;'>
<div style='font-size: 6rem; color: #8e7a72; filter: drop-shadow(3px 5px 6px rgba(0,0,0,0.15)); user-select: none; line-height:1;'>🍴</div>
<span style='font-family: "Dosis", sans-serif; font-size: 0.85rem; font-weight: 800; color: #3e2723 !important; text-transform: uppercase; margin-top: 5px;'>Fork</span>
</div>
<div style='width: 260px; height: 260px; background-color: #ffffff; border-radius: 50%; border: 10px double #dedede; box-shadow: inset 0 0 25px rgba(0,0,0,0.06), 0 12px 30px rgba(0,0,0,0.15); display: flex; flex-direction: column; align-items: center; justify-content: center; padding: 25px; text-align: center; position: relative;'>
<div style='position: absolute; top: 12px; bottom: 12px; left: 12px; right: 12px; border: 2.5px dashed #d4a373; border-radius: 50%; pointer-events: none; opacity: 0.65;'></div>
<span style='font-family: "Dosis", sans-serif; font-size: 0.85rem; text-transform: uppercase; letter-spacing: 1.5px; color: #3e2723 !important; font-weight: 800;'>Estimated Wastage</span>
<span style='font-family: "Playfair Display", serif; font-size: 2.5rem; font-weight: 900; color: #d84315 !important; margin: 4px 0; text-shadow: 1px 1px 1px rgba(0,0,0,0.05);'>{predicted_waste:.2f} kg</span>
<span style='font-family: "Dosis", sans-serif; font-size: 0.9rem; font-weight: 800; color: #e65100 !important;'>({waste_percentage:.1f}% Wasted)</span>
<div style='border-top: 2px dashed #e8dfd8; width: 75%; margin: 10px 0;'></div>
<span style='font-family: "Dosis", sans-serif; font-size: 0.85rem; font-weight: 700; color: #2e7d32 !important;'>🌱 {co2_equivalent:.1f} kg CO₂ Impact</span>
<span style='font-family: "Dosis", sans-serif; font-size: 0.85rem; font-weight: 700; color: #e65100 !important; margin-top: 3px;'>₹{financial_loss:.0f} Loss Equivalent</span>
</div>
<div style='display: flex; flex-direction: column; align-items: center; justify-content: center;'>
<div style='font-size: 6rem; color: #8e7a72; filter: drop-shadow(3px 5px 6px rgba(0,0,0,0.15)); user-select: none; line-height:1;'>🥄</div>
<span style='font-family: "Dosis", sans-serif; font-size: 0.85rem; font-weight: 800; color: #3e2723 !important; text-transform: uppercase; margin-top: 5px;'>Spoon</span>
</div>
</div>
<div style='text-align: center; margin-top: 25px; font-family: "Playfair Display", Georgia, serif; font-size: 1.25rem; color: #b23b3b !important; font-style: italic; font-weight: 800; border-top: 2px dashed #8d6e63; padding-top: 15px; text-shadow: 1px 1px 1px rgba(255, 255, 255, 0.95);'>"A tray of awareness: Respect Sabilah's Canteen ingredients, plan kitchen volume, preserve the planet."</div>
</div>"""
        st.markdown(canteen_tray_html, unsafe_allow_html=True)
        
        # KPI Panels
        kpi_col1, kpi_col2, kpi_col3 = st.columns(3)
        
        with kpi_col1:
            st.markdown(
                f"""
                <div class='metric-panel'>
                    <div class='panel-title'>🍱 Lost Servings</div>
                    <div class='panel-value'>{meals_lost} servings</div>
                    <div class='panel-sub'>Could have fed university students</div>
                </div>
                """,
                unsafe_allow_html=True
            )
            
        with kpi_col2:
            st.markdown(
                f"""
                <div class='metric-panel' style='border-left-color: #cf8455 !important;'>
                    <div class='panel-title'>💸 Cost Deficiency</div>
                    <div class='panel-value'>₹{financial_loss:,.2f}</div>
                    <div class='panel-sub'>At standard cost of ₹100 per kg</div>
                </div>
                """,
                unsafe_allow_html=True
            )
            
        with kpi_col3:
            st.markdown(
                f"""
                <div class='metric-panel' style='border-left-color: #4b6b55 !important;'>
                    <div class='panel-title'>🌳 CO₂ Greenhouse Burden</div>
                    <div class='panel-value'>{co2_equivalent:.2f} kg CO₂</div>
                    <div class='panel-sub'>Agriculture and landfill footprint</div>
                </div>
                """,
                unsafe_allow_html=True
            )

        # AI RECOMMENDER & KITCHEN OPTIMIZER ENGINE
        st.markdown("<div class='custom-card' style='margin-top: 20px;'>", unsafe_allow_html=True)
        st.markdown("<h4>💡 AI Smart Canteen Optimization Recommendations</h4>", unsafe_allow_html=True)
        
        weather_adjustment = {"Sunny": 0.205, "Cloudy": 0.195, "Rainy": 0.185}
        optimal_qty_per_student = weather_adjustment[weather]
        optimal_cooked_qty = attendance * optimal_qty_per_student
        discrepancy = cooked_qty - optimal_cooked_qty
        
        col_rec_left, col_rec_right = st.columns([8, 4])
        
        with col_rec_left:
            if discrepancy > 3.0:
                saved_waste = discrepancy * 0.8
                saved_money = saved_waste * 100
                saved_co2 = saved_waste * 2.5
                
                st.markdown(
                    f"""
                    <div class='rec-box'>
                        <h5 style='color: #a06e10; margin-top: 0; font-family: "Dosis", sans-serif; font-size: 1.15rem; font-weight:700;'>⚠️ Alert: Over-Cooking Detected!</h5>
                        <p style='margin: 5px 0 10px 0; font-size: 0.95rem; color: #5a4b2a;'>
                            You are cooking <strong>{cooked_qty:.1f} kg</strong> for <strong>{attendance} students</strong> under <strong>{weather} weather</strong> ({cooked_qty/attendance*1000:.0f}g per student). 
                            Our models suggest the optimal target for today is <strong>{optimal_cooked_qty:.1f} kg</strong>.
                        </p>
                        <hr style='border-top: 1px dashed #f2e3cd; margin: 10px 0;'>
                        <span style='color: #2e7d32 !important; font-weight: bold;'>🌱 Suggested Adjustment:</span> Reduce prep quantity by <strong>{discrepancy:.1f} kg</strong> to save approx. <strong>{saved_waste:.1f} kg</strong> of food waste, avoiding <strong>₹{saved_money:.0f}</strong> in cost and <strong>{saved_co2:.1f} kg of CO₂</strong> emissions!
                    </div>
                    """,
                    unsafe_allow_html=True
                )
            elif discrepancy < -5.0:
                st.markdown(
                    f"""
                    <div class='rec-box' style='border-left-color: #b23b3b; background-color: #fff5f5; border-color: #ffd8d8;'>
                        <h5 style='color: #b23b3b; margin-top: 0; font-family: "Dosis", sans-serif; font-size: 1.15rem; font-weight:700;'>🚨 Alert: Risk of Food Shortage!</h5>
                        <p style='margin: 5px 0 0 0; font-size: 0.95rem; color: #6b2424;'>
                            You are cooking <strong>{cooked_qty:.1f} kg</strong>, which averages just <strong>{cooked_qty/attendance*1000:.0f}g per student</strong>. There is a high probability of running out of food. Consider increasing preparation closer to <strong>{optimal_cooked_qty:.1f} kg</strong>.
                        </p>
                    </div>
                    """,
                    unsafe_allow_html=True
                )
            else:
                st.markdown(
                    f"""
                    <div class='rec-box' style='border-left-color: #2e6f40; background-color: #f2fbf4; border-color: #cdecd5;'>
                        <h5 style='color: #1b3824; margin-top: 0; font-family: "Dosis", sans-serif; font-size: 1.15rem; font-weight:700;'>✅ Perfect Portions!</h5>
                        <p style='margin: 5px 0 0 0; font-size: 0.95rem; color: #2e5a38;'>
                            Superb! Your preparation level of <strong>{cooked_qty:.1f} kg</strong> for <strong>{attendance} students</strong> is perfectly optimized. Wastage will remain minimal.
                        </p>
                    </div>
                    """,
                    unsafe_allow_html=True
                )
        
        with col_rec_right:
            st.markdown("<h5 style='font-family: \"Dosis\", sans-serif; font-weight:700; color:#5d4037;'>💡 Recipe Analysis</h5>", unsafe_allow_html=True)
            high_waste_keywords = ["Chicken", "Fish", "Mutton", "Parotta"]
            low_waste_keywords = ["Pongal", "Idly", "Upma", "Dosa"]
            
            menu_detected = False
            for kw in high_waste_keywords:
                if kw in selected_menu:
                    st.warning(f"🍗 **High-Value Item**: *{kw}* detected. Historical logs show severe monetary waste when overcooked. Measure attendance accurately!")
                    menu_detected = True
                    break
            if not menu_detected:
                for kw in low_waste_keywords:
                    if kw in selected_menu:
                        st.info(f"🌾 **Comfort Item**: *{kw}* detected. These items represent stable consumption curves. Leftover portions pose low monetary losses.")
                        menu_detected = True
                        break
            if not menu_detected:
                st.write("🍏 Standard recipe profiles apply. Keep ingredients stored in dry refrigeration to optimize secondary usage.")

        st.markdown("</div>", unsafe_allow_html=True)

# ============================================================
# TAB 2: WHAT-IF OPTIMIZATION PLAYGROUND
# ============================================================
with tab_simulator:
    st.markdown("<h3 class='content-heading'>📊 Interactive Kitchen 'What-If' Planner</h3>", unsafe_allow_html=True)
    st.write("Use this simulator to test optimization scenarios and instantly see standard equivalencies for the money and carbon saved.")
    
    st.markdown("<div class='custom-card'>", unsafe_allow_html=True)
    st.markdown("<h4>⚙️ Adjustment Simulator Sandbox</h4>", unsafe_allow_html=True)
    
    col_sim_1, col_sim_2 = st.columns(2)
    
    with col_sim_1:
        st.markdown("##### Initial Scheduled Shift")
        sim_attendance = st.slider("Simulated Shift Attendance (Students)", min_value=300, max_value=500, value=450, key="sim_att")
        sim_cooked = st.number_input("Standard Cooking Target (kg)", min_value=50.0, max_value=150.0, value=95.0, key="sim_cook_orig")
        
    with col_sim_2:
        st.markdown("##### Optimized Canteen Strategy")
        st.write("Canteen managers can adjust the cooked quantity down to see the environmental offsets and money saved.")
        sim_cooked_opt = st.slider("Optimized Preparation Target (kg)", min_value=50.0, max_value=150.0, value=85.0, key="sim_cook_opt")
        
    # Calculate simulation differences
    weight_saved = sim_cooked - sim_cooked_opt
    
    st.markdown("</div>", unsafe_allow_html=True)
    
    if weight_saved > 0:
        money_saved = weight_saved * 100
        co2_saved = weight_saved * 2.5
        meals_saved = int(weight_saved / 0.35)
        
        # Standard Visual Equivalencies
        st.markdown("### 🏆 Simulated Optimization Impact Results")
        
        sim_col1, sim_col2, sim_col3 = st.columns(3)
        
        with sim_col1:
            st.markdown(
                f"""
                <div class='metric-panel' style='border-left-color: #2e6f40 !important;'>
                    <div class='panel-title'>💰 Total Cash Retained</div>
                    <div class='panel-value'>₹{money_saved:,.2f} Saved</div>
                    <div class='panel-sub'>Saved from raw ingredient overheads</div>
                </div>
                """,
                unsafe_allow_html=True
            )
            
        with sim_col2:
            st.markdown(
                f"""
                <div class='metric-panel' style='border-left-color: #3a86c8 !important;'>
                    <div class='panel-title'>🍱 Saved Servings</div>
                    <div class='panel-value'>{meals_saved} Meals</div>
                    <div class='panel-sub'>Equivalent student portions saved</div>
                </div>
                """,
                unsafe_allow_html=True
            )
            
        with sim_col3:
            st.markdown(
                f"""
                <div class='metric-panel' style='border-left-color: #e76f51 !important;'>
                    <div class='panel-title'>🌳 Eco CO₂ Equivalency</div>
                    <div class='panel-value'>{co2_saved:.1f} kg CO₂ Saved</div>
                    <div class='panel-sub'>Equivalent to planting {co2_saved * 0.04:.2f} trees!</div>
                </div>
                """,
                unsafe_allow_html=True
            )
            
        # Optimization progress meter
        savings_pct = (weight_saved / sim_cooked) * 100
        st.info(f"💡 By reducing preparation from **{sim_cooked:.1f} kg** to **{sim_cooked_opt:.1f} kg** (a **{savings_pct:.1f}% reduction**), you effectively match consumption boundaries, preventing raw material overflow without starving students.")
    else:
        st.warning("⚠️ Adjust the 'Optimized Preparation Target' below the 'Standard Cooking Target' to calculate the optimization metrics and environmental savings.")

    # Practical Guide expanders for staff
    st.markdown("<h4 class='content-heading'>📋 Canteen Staff Smart Operations Guide</h4>", unsafe_allow_html=True)
    with st.expander("📝 1. Dynamic Quantity Target Rule"):
        st.write("Standard Portions average **0.20 kg** per student on sunny days. Trim targets to **0.18 kg** per student on rainy days to account for lower commuter attendance.")
    with st.expander("❄️ 2. Safe Leftovers Management"):
        st.write("For high-value comfort items (Pongal, Idly, Veg Biryani), cool leftovers quickly to 4°C for secondary usage in breakfast side-dishes, complying with campus health rules.")
    with st.expander("📊 3. Ingredient Prep Management"):
        st.write("Pre-portion vegetable prep based on local weather reports. Chop only 80% of target recipe veggies, holding the remaining 20% in dry cold-storage until live attendance thresholds are verified.")

# ============================================================
# TAB 3: HISTORICAL CANTEEN ANALYTICS & INSIGHTS
# ============================================================
with tab_analytics:
    st.markdown("<h3 class='content-heading'>📊 Mess Historical Wastage Analytics Dashboard</h3>", unsafe_allow_html=True)
    
    if df_historical is not None:
        # Display aggregate KPI counters
        tot_records = len(df_historical)
        total_waste_tonnes = df_historical['Wasted_Qty(kg)'].sum() / 1000
        avg_waste_val = df_historical['Wasted_Qty(kg)'].mean()
        avg_att = df_historical['Attendance'].mean()
        overall_waste_pct = (df_historical['Wasted_Qty(kg)'].sum() / df_historical['Cooked_Qty(kg)'].sum()) * 100
        total_co2_tonnes = total_waste_tonnes * 2.5
        
        col_kpi1, col_kpi2, col_kpi3, col_kpi4 = st.columns(4)
        
        with col_kpi1:
            st.markdown(
                f"""
                <div class='metric-panel'>
                    <div class='panel-title'>📅 Total Shifts Logged</div>
                    <div class='panel-value'>{tot_records} shifts</div>
                </div>
                """,
                unsafe_allow_html=True
            )
        with col_kpi2:
            st.markdown(
                f"""
                <div class='metric-panel' style='border-left-color: #cf8455 !important;'>
                    <div class='panel-title'>📉 Cumulative Food Waste</div>
                    <div class='panel-value'>{total_waste_tonnes:.2f} t</div>
                </div>
                """,
                unsafe_allow_html=True
            )
        with col_kpi3:
            st.markdown(
                f"""
                <div class='metric-panel' style='border-left-color: #4b6b55 !important;'>
                    <div class='panel-title'>🌳 CO₂ Carbon Burden</div>
                    <div class='panel-value'>{total_co2_tonnes:.2f} t</div>
                </div>
                """,
                unsafe_allow_html=True
            )
        with col_kpi4:
            st.markdown(
                f"""
                <div class='metric-panel' style='border-left-color: #3a86c8 !important;'>
                    <div class='panel-title'>⚖️ Average Waste Rate</div>
                    <div class='panel-value'>{avg_waste_val:.2f} kg ({overall_waste_pct:.1f}%)</div>
                </div>
                """,
                unsafe_allow_html=True
            )
            
        # Graphical Analysis Section
        st.write("")
        st.markdown("<h4 style='font-family: \"Dosis\", sans-serif; font-weight:700; color:#5d4037;'>📈 Interactive Mess Charts</h4>", unsafe_allow_html=True)
        
        sns.set_theme(style="white")
        plt.rcParams.update({
            'font.family': 'sans-serif',
            'font.sans-serif': ['DejaVu Sans', 'Arial'],
            'text.color': '#1b3824',
            'axes.labelcolor': '#1b3824',
            'xtick.color': '#4f6e58',
            'ytick.color': '#4f6e58',
            'axes.edgecolor': '#e1eee5'
        })
        
        chart_col1, chart_col2 = st.columns(2)
        
        with chart_col1:
            st.markdown("<div class='custom-card'>", unsafe_allow_html=True)
            st.markdown("<h5>📅 Weekly Wastage Patterns (Average per Day)</h5>", unsafe_allow_html=True)
            
            day_order = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday']
            df_day = df_historical.groupby('Day')['Wasted_Qty(kg)'].mean().reindex(day_order).reset_index()
            
            fig, ax = plt.subplots(figsize=(6, 4))
            sns.barplot(
                x='Day', y='Wasted_Qty(kg)', data=df_day, 
                palette=['#4f6e58' if d != 'Wednesday' else '#d4a373' for d in day_order],
                ax=ax
            )
            ax.set_ylabel("Wastage Amount (kg)")
            ax.set_xlabel("Day of Week")
            plt.xticks(rotation=45)
            sns.despine()
            plt.tight_layout()
            st.pyplot(fig)
            st.markdown("</div>", unsafe_allow_html=True)
            
        with chart_col2:
            st.markdown("<div class='custom-card'>", unsafe_allow_html=True)
            st.markdown("<h5>🌤️ Weather Conditions vs. Student Attendance</h5>", unsafe_allow_html=True)
            
            fig, ax = plt.subplots(figsize=(6, 4))
            sns.boxplot(
                x='Weather', y='Attendance', data=df_historical,
                palette=['#e9d8a6', '#94d2bd', '#0a9396'],
                ax=ax
            )
            ax.set_ylabel("Student Attendance")
            ax.set_xlabel("Weather")
            sns.despine()
            plt.tight_layout()
            st.pyplot(fig)
            st.markdown("</div>", unsafe_allow_html=True)
            
        chart_col3, chart_col4 = st.columns(2)
        
        with chart_col3:
            st.markdown("<div class='custom-card'>", unsafe_allow_html=True)
            st.markdown("<h5>🎯 Attendance & Cooked Volume vs. Wastage Curve</h5>", unsafe_allow_html=True)
            
            fig, ax = plt.subplots(figsize=(6, 4))
            sns.scatterplot(
                x='Attendance', y='Wasted_Qty(kg)', hue='Weather',
                palette='viridis', data=df_historical, alpha=0.8, ax=ax
            )
            ax.set_xlabel("Attendance (Students)")
            ax.set_ylabel("Wastage Amount (kg)")
            sns.despine()
            plt.tight_layout()
            st.pyplot(fig)
            st.markdown("</div>", unsafe_allow_html=True)
            
        with chart_col4:
            st.markdown("<div class='custom-card'>", unsafe_allow_html=True)
            st.markdown("<h5>🏆 Canteen Menu Wastage Leaderboard</h5>", unsafe_allow_html=True)
            
            df_menu = df_historical.groupby(['Meal_Type', 'Menu'])['Wasted_Qty(kg)'].mean().reset_index()
            df_menu = df_menu.sort_values(by='Wasted_Qty(kg)', ascending=False).head(5)
            
            fig, ax = plt.subplots(figsize=(6, 4))
            sns.barplot(
                x='Wasted_Qty(kg)', y='Menu', data=df_menu,
                palette='flare', ax=ax
            )
            ax.set_xlabel("Average Waste Volume (kg)")
            ax.set_ylabel("")
            sns.despine()
            plt.tight_layout()
            st.pyplot(fig)
            st.markdown("</div>", unsafe_allow_html=True)
            
        # Detailed Tabular Breakdown
        st.markdown("<h4 style='font-family: \"Dosis\", sans-serif; font-weight:700; color:#5d4037;'>📋 Detailed Mess Menu Wastage Breakdown</h4>", unsafe_allow_html=True)
        df_full_breakdown = df_historical.groupby(['Day', 'Meal_Type', 'Menu', 'Weather'])[['Attendance', 'Cooked_Qty(kg)', 'Wasted_Qty(kg)']].mean().reset_index()
        df_full_breakdown['Waste_Pct'] = (df_full_breakdown['Wasted_Qty(kg)'] / df_full_breakdown['Cooked_Qty(kg)']) * 100
        
        st.dataframe(
            df_full_breakdown.sort_values(by='Waste_Pct', ascending=False).style.format({
                'Attendance': '{:.0f}',
                'Cooked_Qty(kg)': '{:.2f} kg',
                'Wasted_Qty(kg)': '{:.2f} kg',
                'Waste_Pct': '{:.1f}%'
            }),
            use_container_width=True
        )
        
    else:
        st.warning("⚠️ Historical database `food_wastage.csv` could not be found! Please run the training script first to populate records.")

# --- FOOTER ---
st.markdown(
    """
    <div class='footer-text'>
        🍱 <strong>Eco-Mess</strong> Canteen Optimization Engine • Designed for university dining services<br>
        Developed by Sabilah Sathak | B.Tech Artificial Intelligence & Data Science
    </div>
    """,
    unsafe_allow_html=True
)
