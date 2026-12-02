"""
=================================================================================
Custom CSS Styles for Madrid Traffic Dashboard
=================================================================================
This module provides visual styling for the Streamlit dashboard including:
- Global typography (Poppins font from Google Fonts)
- Gradient backgrounds and animated cards
- Dark-themed sidebar navigation
- Medal/ranking displays for data visualization
- Interactive hover effects and transitions

Used by: dashboard.py
=================================================================================
"""

import streamlit as st

def apply_custom_css():
    """
    Inject custom CSS into the Streamlit app.

    This function applies comprehensive styling to transform the default
    Streamlit appearance into a modern, professional dashboard design.

    Style Categories:
        - Global: Font family, hidden branding, header gradients
        - Metrics: Gradient cards with hover animations
        - Sidebar: Dark gradient theme with cyan accents
        - Buttons: Rounded gradient buttons with shadow effects
        - Cards: Multiple card styles (wow, gradient, glass)
        - Medals: Gold/Silver/Bronze ranking displays
        - Utilities: Question boxes, insight boxes, tech badges
    """

    st.markdown("""
    <style>
        /* =============================================================
           GLOBAL STYLES
           ============================================================= */

        /* Import Poppins font for modern, clean typography */
        @import url('https://fonts.googleapis.com/css2?family=Poppins:wght@300;400;500;600;700&display=swap');

        /* Apply font family to main content area */
        .main {
            font-family: 'Poppins', sans-serif;
        }

        /* Hide default Streamlit branding for cleaner look */
        #MainMenu {visibility: hidden;}
        footer {visibility: hidden;}

        /* =============================================================
           TYPOGRAPHY - Headers with Gradient Effect
           ============================================================= */

        /* H1: Blue gradient text effect */
        h1 {
            background: linear-gradient(120deg, #1E3A5F 0%, #3498DB 100%);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
            font-weight: 700;
            font-size: 2.5rem !important;
            margin-bottom: 20px;
        }

        /* H2, H3: Solid dark color for readability */
        h2, h3 {
            color: #2C3E50;
            font-weight: 600;
        }

        /* =============================================================
           METRIC CARDS - Gradient Background with Hover Effect
           ============================================================= */

        /* Base metric container styling */
        [data-testid="metric-container"] {
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            border-radius: 15px;
            padding: 20px;
            box-shadow: 0 10px 40px rgba(102, 126, 234, 0.3);
            transition: transform 0.3s ease, box-shadow 0.3s ease;
        }

        /* Hover: Lift up effect with enhanced shadow */
        [data-testid="metric-container"]:hover {
            transform: translateY(-5px);
            box-shadow: 0 15px 50px rgba(102, 126, 234, 0.4);
        }

        /* Metric label: Semi-transparent white */
        [data-testid="metric-container"] label {
            color: rgba(255,255,255,0.9) !important;
            font-weight: 500;
        }

        /* Metric value: Bold white text */
        [data-testid="metric-container"] [data-testid="stMetricValue"] {
            color: white !important;
            font-size: 2rem !important;
            font-weight: 700;
        }

        /* =============================================================
           SIDEBAR - Dark Gradient Theme
           ============================================================= */

        /* Sidebar background: Dark blue gradient */
        [data-testid="stSidebar"] {
            background: linear-gradient(180deg, #1a1a2e 0%, #16213e 50%, #0f3460 100%);
        }

        /* Radio button labels: White text */
        [data-testid="stSidebar"] .stRadio label, 
        [data-testid="stSidebar"] .stRadio label p {
            color: #ffffff !important;
            opacity: 1 !important;    
            font-size: 1rem;
            padding: 5px 0;
        }

        /* Radio hover: Cyan highlight for interactivity */
        [data-testid="stSidebar"] .stRadio label:hover {
            color: #00d4ff !important;
        }

        /* =============================================================
           BUTTONS - Gradient with Shadow
           ============================================================= */

        /* Button base: Purple gradient with rounded corners */
        .stButton > button {
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            border: none;
            border-radius: 25px;
            padding: 12px 30px;
            font-weight: 600;
            font-size: 1rem;
            transition: all 0.3s ease;
            box-shadow: 0 5px 20px rgba(102, 126, 234, 0.4);
        }

        /* Button hover: Lift effect with stronger shadow */
        .stButton > button:hover {
            transform: translateY(-3px);
            box-shadow: 0 8px 30px rgba(102, 126, 234, 0.6);
        }

        /* =============================================================
           EXPANDER & DATAFRAME
           ============================================================= */

        /* Expander header: Light gray gradient */
        .streamlit-expanderHeader {
            background: linear-gradient(90deg, #f8f9fa 0%, #e9ecef 100%);
            border-radius: 10px;
            font-weight: 600;
        }

        /* DataFrame: Rounded corners with shadow */
        .stDataFrame {
            border-radius: 15px;
            overflow: hidden;
            box-shadow: 0 5px 20px rgba(0,0,0,0.1);
        }

        /* =============================================================
           CARD COMPONENTS - Multiple Styles
           ============================================================= */

        /* WOW Card: White background with hover lift */
        .wow-card {
            background: white;
            border-radius: 20px;
            padding: 25px;
            box-shadow: 0 10px 40px rgba(0,0,0,0.1);
            margin: 15px 0;
            transition: transform 0.3s ease;
        }

        .wow-card:hover {
            transform: translateY(-5px);
        }

        /* Gradient Card: Purple gradient for highlights */
        .gradient-card {
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            border-radius: 20px;
            padding: 30px;
            color: white;
            box-shadow: 0 15px 50px rgba(102, 126, 234, 0.3);
        }

        /* Glass Card: Frosted glass effect (glassmorphism) */
        .glass-card {
            background: rgba(255, 255, 255, 0.25);
            backdrop-filter: blur(10px);
            border-radius: 20px;
            padding: 25px;
            border: 1px solid rgba(255, 255, 255, 0.18);
        }

        /* Large stat number with gradient text */
        .stat-number {
            font-size: 3rem;
            font-weight: 700;
            background: linear-gradient(120deg, #667eea 0%, #764ba2 100%);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
        }

        /* =============================================================
           INFO BOXES - Question & Insight Highlights
           ============================================================= */

        /* Question box: Yellow/amber theme for questions */
        .question-box {
            background: linear-gradient(135deg, #FFF9E6 0%, #FFF3CD 100%);
            border-left: 5px solid #FFC107;
            border-radius: 0 15px 15px 0;
            padding: 20px 25px;
            margin: 20px 0;
            box-shadow: 0 5px 20px rgba(255, 193, 7, 0.2);
        }

        /* Insight box: Green theme for key findings */
        .insight-box {
            background: linear-gradient(135deg, #E8F5E9 0%, #C8E6C9 100%);
            border-left: 5px solid #4CAF50;
            border-radius: 0 15px 15px 0;
            padding: 20px 25px;
            margin: 20px 0;
            box-shadow: 0 5px 20px rgba(76, 175, 80, 0.2);
        }

        /* Tech badge: Small pill-shaped labels for SQL techniques */
        .tech-badge {
            display: inline-block;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            padding: 5px 15px;
            border-radius: 20px;
            font-size: 0.85rem;
            margin: 3px;
            font-weight: 500;
        }

        /* =============================================================
           ANIMATED BORDER - Glowing Effect
           ============================================================= */

        /* Container for animated border effect */
        .animated-border {
            position: relative;
            background: white;
            border-radius: 20px;
            padding: 25px;
        }

        /* Pseudo-element creates animated gradient border */
        .animated-border::before {
            content: '';
            position: absolute;
            top: -3px;
            left: -3px;
            right: -3px;
            bottom: -3px;
            background: linear-gradient(45deg, #667eea, #764ba2, #f093fb, #f5576c, #667eea);
            background-size: 400%;
            border-radius: 22px;
            z-index: -1;
            animation: glowing 20s linear infinite;
        }

        /* Keyframes: Moves gradient position for glowing effect */
        @keyframes glowing {
            0% { background-position: 0 0; }
            50% { background-position: 400% 0; }
            100% { background-position: 0 0; }
        }

        /* =============================================================
           MEDAL COMPONENTS - Ranking Display (Gold/Silver/Bronze)
           ============================================================= */

        /* Gold medal: 1st place - largest size */
        .medal-gold {
            background: linear-gradient(135deg, #FFD700 0%, #FFA500 100%);
            border-radius: 50%;
            width: 60px;
            height: 60px;
            display: flex;
            align-items: center;
            justify-content: center;
            font-size: 1.5rem;
            margin: 0 auto 10px;
            box-shadow: 0 5px 20px rgba(255, 215, 0, 0.5);
        }

        /* Silver medal: 2nd place - medium size */
        .medal-silver {
            background: linear-gradient(135deg, #C0C0C0 0%, #A8A8A8 100%);
            border-radius: 50%;
            width: 55px;
            height: 55px;
            display: flex;
            align-items: center;
            justify-content: center;
            font-size: 1.3rem;
            margin: 0 auto 10px;
            box-shadow: 0 5px 20px rgba(192, 192, 192, 0.5);
        }

        /* Bronze medal: 3rd place - smallest size */
        .medal-bronze {
            background: linear-gradient(135deg, #CD7F32 0%, #A0522D 100%);
            border-radius: 50%;
            width: 50px;
            height: 50px;
            display: flex;
            align-items: center;
            justify-content: center;
            font-size: 1.2rem;
            margin: 0 auto 10px;
            box-shadow: 0 5px 20px rgba(205, 127, 50, 0.5);
        }

        /* =============================================================
           PROGRESS BAR
           ============================================================= */

        /* Progress container: Gray background track */
        .progress-container {
            background: #e0e0e0;
            border-radius: 10px;
            height: 10px;
            margin: 10px 0;
            overflow: hidden;
        }

        /* Progress bar: Gradient fill with animation */
        .progress-bar {
            background: linear-gradient(90deg, #667eea 0%, #764ba2 100%);
            height: 100%;
            border-radius: 10px;
            transition: width 1s ease;
        }

        /* =============================================================
           FOOTER
           ============================================================= */

        /* Footer: Dark gradient matching sidebar theme */
        .footer {
            text-align: center;
            padding: 30px;
            margin-top: 50px;
            background: linear-gradient(135deg, #1a1a2e 0%, #16213e 100%);
            border-radius: 20px 20px 0 0;
            color: white;
        }

        /* Footer links: Cyan color for visibility */
        .footer a {
            color: #00d4ff;
            text-decoration: none;
        }
    </style>
    """, unsafe_allow_html=True)