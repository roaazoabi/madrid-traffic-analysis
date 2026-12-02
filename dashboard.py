"""
=================================================================================
Stage E - Traffic Data Dashboard (Streamlit)
=================================================================================
This dashboard reads data from SQLite (GOLD database) and displays:
- 6 analytical questions with answers
- 5 visualizations (2 Matplotlib, 2 Interactive, 1 additional)
- Sample data tables with colors
- User feedback form

Run in Terminal with: streamlit run dashboard.py
=================================================================================
"""

import streamlit as st
import pandas as pd
import sqlite3
import matplotlib.pyplot as plt
import seaborn as sns
import numpy as np
from datetime import datetime

# Here we import the new design file we created
from styles import apply_custom_css

# =============================================================================
# CONFIG
# =============================================================================

SQLITE_DB = "dashboard_gold.db"

st.set_page_config(
    page_title="🚗 Madrid Traffic Dashboard 2024",
    page_icon="🚗",
    layout="wide",
    initial_sidebar_state="expanded"
)

# =============================================================================
# APPLY STYLES (FROM styles.py)
# =============================================================================
apply_custom_css()

# =============================================================================
# DATABASE
# =============================================================================

# Caches the database connection to boost performance and avoid reloading
@st.cache_resource
def get_connection():
    return sqlite3.connect(SQLITE_DB, check_same_thread=False)

def load_table(table_name):
    """Load a table from SQLite database into a pandas DataFrame."""
    conn = get_connection()
    return pd.read_sql(f"SELECT * FROM {table_name}", conn)

# =============================================================================
# SIDEBAR
# =============================================================================

def render_sidebar():
    with st.sidebar:
        st.markdown("""
        <div style="text-align: center; padding: 0px 0;">
            <div style="font-size: 4rem; margin-bottom: -25px;">🚗</div>
            <h2 style="color: white; margin: 0; font-size: 1.5rem;">Madrid Traffic</h2>
            <p style="color: #00d4ff; margin: -15px 0;">Analysis Dashboard 2024</p>
        </div>
        """, unsafe_allow_html=True)

        st.markdown("---")

        page = st.radio(
            "📍 Navigation",
            [
                "🏠 Home",
                "⏰ Q1: Peak Hours",
                "🧊 Q2: CUBE Analysis",
                "📈 Q3: Monthly Trends",
                "🏆 Q4: District Ranking",
                "📅 Q5: Weekday vs Weekend",
                "🎯 Q6: Sensor Performance",
                "📋 Sample Data",
                "💬 Feedback"
            ]
        )

        st.markdown("""
        <div style="padding: 20px; background: rgba(255,255,255,0.1); border-radius: 15px; text-align: center;">
            <p style="color: #00d4ff; font-size: 0.9rem; margin: 0;">📊 Powered by</p>
            <p style="color: white; font-weight: 600; margin: 5px 0;">DuckDB + SQLite + Streamlit</p>
        </div>
        """, unsafe_allow_html=True)

        st.markdown("---")

        st.markdown("""
        <div style="text-align: center; color: rgba(255,255,255,0.6); font-size: 0.8rem;">
            <p>🎓 Big Data Analysis Course</p>
            <p>Hadassah Academic College</p>
            <p>2025-2026</p>
        </div>
        """, unsafe_allow_html=True)

    return page

# =============================================================================
# HOME PAGE - WOW
# =============================================================================

def page_home():
    # Hero Section
    st.markdown("""
    <div style="text-align: center; padding: 0px 0;">
        <h1 style="font-size: 3.5rem !important; margin-bottom: 10px;">
            <span style="color: inherit; -webkit-text-fill-color: initial;">🚗</span>
             Madrid Traffic Analysis
        </h1>
        <p style="font-size: 1.3rem; color: #666; max-width: 700px; margin: 0 auto;">
             Explore Madrid's traffic patterns with advanced SQL analytics and 
             interactive visualizations that reveal the city's hidden flow 
       </p>
    </div>
    """, unsafe_allow_html=True)

    # Animated Stats Cards
    st.markdown("---")

    col1, col2, col3, col4 = st.columns(4)

    try:
        district_data = load_table("q4_district_ranking")
        sensor_data = load_table("q6_sensor_performance")
        monthly_data = load_table("q3_monthly_trend")

        total_traffic = district_data['total_traffic'].sum() if 'total_traffic' in district_data.columns else 0

        with col1:
            st.markdown(f"""
            <div class="gradient-card" style="text-align: center;">
                <div style="font-size: 2.5rem;">🏘️</div>
                <div style="font-size: 2.5rem; font-weight: 700;">{len(district_data)}</div>
                <div style="font-size: 1rem; opacity: 0.9;">Districts Analyzed</div>
            </div>
            """, unsafe_allow_html=True)

        with col2:
            st.markdown(f"""
            <div class="gradient-card" style="text-align: center; background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%);">
                <div style="font-size: 2.5rem;">🚦</div>
                <div style="font-size: 2.4rem; font-weight: 700;">{total_traffic/1e9:.2f}B</div>
                <div style="font-size: 1rem; opacity: 0.9;">Total Traffic</div>
            </div>
            """, unsafe_allow_html=True)

        with col3:
            st.markdown(f"""
            <div class="gradient-card" style="text-align: center; background: linear-gradient(135deg, #4facfe 0%, #00f2fe 100%);">
                <div style="font-size: 2.5rem;">📡</div>
                <div style="font-size: 2.5rem; font-weight: 700;">{len(sensor_data)}</div>
                <div style="font-size: 1rem; opacity: 0.9;">Sensors</div>
            </div>
            """, unsafe_allow_html=True)

        with col4:
            num_months = monthly_data['month'].nunique() if 'month' in monthly_data.columns else 12
            st.markdown(f"""
            <div class="gradient-card" style="text-align: center; background: linear-gradient(135deg, #43e97b 0%, #38f9d7 100%);">
                <div style="font-size: 2.5rem;">📅</div>
                <div style="font-size: 2.5rem; font-weight: 700;">{num_months}</div>
                <div style="font-size: 1rem; opacity: 0.9;">Months of Data</div>
            </div>
            """, unsafe_allow_html=True)
    except:
        st.info("Loading data...")

    st.markdown("<br>", unsafe_allow_html=True)

    # Story Section
    col1, col2 = st.columns([2, 1])

    with col1:
        st.markdown("""
        <div class="wow-card">
            <h2>📖 The Story We Tell</h2>
            <p style="font-size: 1.1rem; color: #555; line-height: 1.8;">
                This dashboard explores <strong>traffic patterns in Madrid</strong> throughout 2024. 
                We analyze data from hundreds of traffic sensors across multiple districts to uncover 
                fascinating insights about urban mobility.
                These insights support data-driven decisions for traffic planning, congestion management,
                and smarter urban mobility.
            </p>
            <div style="margin-top: 20px;">
                <span class="tech-badge">🔍 6 Key Questions</span>
                <span class="tech-badge">📊 5+ Visualizations</span>
                <span class="tech-badge">🎛️ Interactive Filters</span>
                <span class="tech-badge">📈 Advanced SQL</span>
            </div>
        </div>
        """, unsafe_allow_html=True)

    with col2:
        st.markdown("""
        <div class="wow-card" style="background: linear-gradient(135deg, #1a1a2e 0%, #16213e 100%); color: white;">
            <h3 style="color: #00d4ff;">🎯 Key Questions</h3>
            <ul style="list-style: none; padding: 0;">
                <li style="padding: 8px 0; border-bottom: 1px solid rgba(255,255,255,0.1);">⏰ Peak Hours Analysis</li>
                <li style="padding: 8px 0; border-bottom: 1px solid rgba(255,255,255,0.1);">🧊 CUBE Multi-dimensional</li>
                <li style="padding: 8px 0; border-bottom: 1px solid rgba(255,255,255,0.1);">📈 Monthly Trends</li>
                <li style="padding: 8px 0; border-bottom: 1px solid rgba(255,255,255,0.1);">🏆 District Ranking</li>
                <li style="padding: 8px 0; border-bottom: 1px solid rgba(255,255,255,0.1);">📅 Weekday vs Weekend</li>
                <li style="padding: 8px 0;">🎯 Sensor Performance</li>
            </ul>
        </div>
        """, unsafe_allow_html=True)

    # Quick Charts
    st.markdown("<br>", unsafe_allow_html=True)
    st.markdown("### 📊 Quick Insights")

    col1, col2 = st.columns(2)

    with col1:
        try:
            hourly_data = load_table("hourly_pattern")

            fig, ax = plt.subplots(figsize=(10, 5))
            fig.patch.set_facecolor('#0e1117')
            ax.set_facecolor('#0e1117')

            colors = {'M30': '#667eea', 'URB': '#f093fb', 'other': '#43e97b'}

            for stype in hourly_data['element_type'].unique():
                subset = hourly_data[hourly_data['element_type'] == stype]
                ax.plot(subset['hour'], subset['avg_traffic'],
                       marker='o', label=stype, linewidth=3, markersize=6,
                       color=colors.get(stype, '#ffffff'))
                ax.fill_between(subset['hour'], subset['avg_traffic'], alpha=0.2, color=colors.get(stype, '#ffffff'))

            ax.set_xlabel('Hour of Day', fontsize=12, color='white')
            ax.set_ylabel('Average Traffic', fontsize=12, color='white')
            ax.set_title('🕐 24-Hour Traffic Pattern', fontsize=14, fontweight='bold', color='white')
            ax.legend(facecolor='#1a1a2e', labelcolor='white')
            ax.tick_params(colors='white')
            ax.grid(True, alpha=0.2, color='white')

            for spine in ax.spines.values():
                spine.set_color('white')
                spine.set_alpha(0.3)

            plt.tight_layout()
            st.pyplot(fig)
        except:
            st.info("Hourly data loading...")

    with col2:
        try:
            daily_data = load_table("daily_pattern")

            fig, ax = plt.subplots(figsize=(10, 5))
            fig.patch.set_facecolor('#0e1117')
            ax.set_facecolor('#0e1117')

            colors = ['#f5576c' if d in ['Saturday', 'Sunday'] else '#667eea' for d in daily_data['day_name']]

            bars = ax.bar(daily_data['day_name'], daily_data['avg_traffic'],
                         color=colors, edgecolor='white', linewidth=2, alpha=0.9)

            ax.set_xlabel('Day of Week', fontsize=12, color='white')
            ax.set_ylabel('Average Traffic', fontsize=12, color='white')
            ax.set_title('📅 Weekly Traffic Pattern', fontsize=14, fontweight='bold', color='white')
            ax.tick_params(colors='white')

            for spine in ax.spines.values():
                spine.set_color('white')
                spine.set_alpha(0.3)

            plt.xticks(rotation=45, ha='right')
            plt.tight_layout()
            st.pyplot(fig)
        except:
            st.info("Daily data loading...")

    # Footer
    st.markdown("""
    <div class="footer">
        <p style="font-size: 1.2rem; margin-bottom: 10px;">🚗 Madrid Traffic Analysis Dashboard</p>
        <p style="opacity: 0.7;">Developed with ❤️ using Python, DuckDB, SQLite, and Streamlit</p>
        <p style="opacity: 0.7;"> Created with ❤️ by Marwa Abd Alrzaq & Roaa Zoabi</p>
        <p style="opacity: 0.5; font-size: 0.9rem; margin-top: 15px;">Big Data Analysis – Final Project (2025-2026)</p>
    </div>
    """, unsafe_allow_html=True)


# =============================================================================
# Q1: PEAK HOURS
# =============================================================================

def page_q1():
    st.markdown("""
    <h1><span style="color: inherit; -webkit-text-fill-color: initial;">⏰</span> Q1: Peak Hours by Sensor Type</h1>
    """, unsafe_allow_html=True)

    # Question Box
    st.markdown("""
    <div class="question-box">
        <h3 style="margin-top: 0;">❓ השאלה / Question</h3>
        <p style="font-size: 1.1rem; margin: 10px 0;"><strong> לכל סוג חיישן (M30/URB/other), מהן 3 השעות העמוסות ביותר?</strong></p>
        <p style="font-size: 1rem; color: #666;">For each sensor type, what are the top 3 busiest hours?</p>
    </div>
    """, unsafe_allow_html=True)

    df = load_table("q1_peak_hours_by_type")

    # SQL Query with nice styling
    with st.expander("🔍 View SQL Query & Techniques"):
        st.code("""
WITH hourly_by_type AS (
    SELECT 
        s.element_type,
        EXTRACT(HOUR FROM e.entry_date) AS hour,
        AVG(e.traffic_intensity) AS avg_intensity,
        COUNT(*) AS num_readings,
        DENSE_RANK() OVER(PARTITION BY s.element_type 
                         ORDER BY AVG(e.traffic_intensity) DESC) AS rank
    FROM events e
    JOIN sensors s ON e.sensor_id = s.id
    GROUP BY s.element_type, EXTRACT(HOUR FROM e.entry_date)
)
SELECT * FROM hourly_by_type WHERE rank <= 3
ORDER BY element_type, rank
        """, language="sql")

        st.markdown("""
        <div style="margin-top: 15px;">
            <span class="tech-badge">CTE</span>
            <span class="tech-badge">JOIN</span>
            <span class="tech-badge">DENSE_RANK()</span>
            <span class="tech-badge">PARTITION BY</span>
            <span class="tech-badge">GROUP BY</span>
        </div>
        """, unsafe_allow_html=True)

    st.markdown("---")

    # Results by Sensor Type - Card Style
    st.markdown("### 🏆 Top 3 Peak Hours by Sensor Type")

    sensor_types = df['element_type'].unique()
    cols = st.columns(len(sensor_types))

    colors_map = {'M30': ('#667eea', '#764ba2'), 'URB': ('#f093fb', '#f5576c'), 'other': ('#43e97b', '#38f9d7')}

    for i, stype in enumerate(sensor_types):
        with cols[i]:
            color1, color2 = colors_map.get(stype, ('#667eea', '#764ba2'))
            subset = df[df['element_type'] == stype]

            st.markdown(f"""
            <div style="background: linear-gradient(135deg, {color1} 0%, {color2} 100%); 
                        border-radius: 20px; padding: 25px; color: white; text-align: center;">
                <h2 style="margin: 0; color: white;">{stype}</h2>
                <p style="opacity: 0.8; margin: 5px 0;">Sensor Type</p>
            </div>
            """, unsafe_allow_html=True)

            for idx, (_, row) in enumerate(subset.iterrows()):
                medal = ["🥇", "🥈", "🥉"][idx] if idx < 3 else ""
                st.markdown(f"""
                <div style="background: white; border-radius: 10px; padding: 15px; margin: 10px 0; 
                            box-shadow: 0 3px 10px rgba(0,0,0,0.1); display: flex; align-items: center;">
                    <span style="font-size: 1.5rem; margin-right: 15px;">{medal}</span>
                    <div>
                        <strong style="font-size: 1.2rem;">{int(row['hour']):02d}:00</strong>
                        <p style="margin: 0; color: #666; font-size: 0.9rem;">{row['avg_intensity']:,.0f} avg intensity</p>
                    </div>
                </div>
                """, unsafe_allow_html=True)

    st.markdown("---")

    # Chart
    st.markdown("### 📊 Visualization (Matplotlib)")

    fig, ax = plt.subplots(figsize=(14, 6))
    fig.patch.set_facecolor('#f8f9fa')
    ax.set_facecolor('#f8f9fa')

    x_pos = 0
    x_ticks = []
    x_labels = []

    for stype in sensor_types:
        subset = df[df['element_type'] == stype]
        color1, color2 = colors_map.get(stype, ('#667eea', '#764ba2'))

        for _, row in subset.iterrows():
            bar = ax.bar(x_pos, row['avg_intensity'], color=color1,
                        edgecolor='white', linewidth=2, width=0.7, alpha=0.9)
            ax.text(x_pos, row['avg_intensity'] + 5, f"{row['avg_intensity']:,.0f}",
                   ha='center', fontsize=9, fontweight='bold')
            x_ticks.append(x_pos)
            x_labels.append(f"{stype}\n{int(row['hour']):02d}:00")
            x_pos += 1
        x_pos += 0.5

    ax.set_xticks(x_ticks)
    ax.set_xticklabels(x_labels, fontsize=10)
    ax.set_ylabel('Average Traffic Intensity', fontsize=12, fontweight='bold')
    ax.set_title('🏆 Top 3 Peak Hours by Sensor Type', fontsize=16, fontweight='bold', pad=20)
    ax.grid(axis='y', alpha=0.3)

    plt.tight_layout()
    st.pyplot(fig)

    # Insights
    st.markdown("""
    <div class="insight-box">
        <h3 style="margin-top: 0;">💡 Key Insights</h3>
        <ul style="font-size: 1.05rem; line-height: 1.8;">
            <li><strong>M30 (Highway)</strong> sensors show extremely high traffic peaks, especially at 14:00, 18:00, and 19:00, reflecting inter-city and commuting flows.</li>
            <li><strong>URB (Urban)</strong> sensors have lower but consistent peaks, likely driven by commercial and local activity rather than long-distance commuting.</li>
            <li>A shared peak around 14:00 appears across all sensor types, indicating a city-wide midday congestion pattern.</li>
            <li>Identifying these peak hours supports better traffic management, signal timing,resource allocation and infrastructure planning.</li>
        </ul>
    </div>
    """, unsafe_allow_html=True)


# =============================================================================
# Q2: CUBE ANALYSIS
# =============================================================================

def page_q2():
    st.markdown(
        '<h1><span style="color: inherit; -webkit-text-fill-color: initial;">🧊</span> Q2: CUBE Analysis - Multi-dimensional Traffic</h1>',
        unsafe_allow_html=True)

    st.markdown("""
    <div class="question-box">
        <h3 style="margin-top: 0;">❓ השאלה / Question</h3>
        <p style="font-size: 1.1rem; margin: 10px 0;"><strong>מה סך התנועה לכל צירוף אפשרי של (סוג חיישן, מחוז, יום בשבוע)?</strong></p>
        <p style="font-size: 1rem; color: #666;"> What is total traffic for every combination of (sensor type, district, day)?</p>
    </div>
    """, unsafe_allow_html=True)

    df = load_table("q2_cube_analysis")

    with st.expander("🔍 View SQL Query & Techniques"):
        st.code("""
SELECT 
    COALESCE(s.element_type, 'ALL') AS element_type,
    COALESCE(CAST(s.district AS VARCHAR), 'ALL') AS district,
    COALESCE(CAST(EXTRACT(DOW FROM e.entry_date) AS VARCHAR), 'ALL') AS day_of_week,
    SUM(e.traffic_intensity) AS total_traffic,
    COUNT(*) AS num_readings,
    ROUND(AVG(e.traffic_intensity), 2) AS avg_traffic
FROM events e
JOIN sensors s ON e.sensor_id = s.id
GROUP BY CUBE(s.element_type, s.district, EXTRACT(DOW FROM e.entry_date))
HAVING SUM(e.traffic_intensity) > 50000
        """, language="sql")

        st.markdown("""
        <div style="margin-top: 15px;">
            <span class="tech-badge">⭐ CUBE</span>
            <span class="tech-badge">COALESCE</span>
            <span class="tech-badge">GROUP BY</span>
            <span class="tech-badge">HAVING</span>
            <span class="tech-badge">JOIN</span>
        </div>
        """, unsafe_allow_html=True)

        st.warning("**🌟 Special Technique:** CUBE creates ALL possible grouping combinations automatically!")

    st.markdown("---")

    # Summary Metrics
    st.markdown("### 📈 CUBE Analysis Summary")

    col1, col2, col3 = st.columns(3)

    with col1:
        grand_total = df[df['element_type'] == 'ALL']['total_traffic'].sum()
        st.metric("🔢 Grand Total", f"{grand_total:,.0f}")

    with col2:
        st.metric("📊 Combinations", f"{len(df):,}")

    with col3:
        st.metric("🔝 Max Value", f"{df['total_traffic'].max():,.0f}")

    st.markdown("---")

    # Data Table
    st.markdown("### 📋 CUBE Results")

    styled_df = df.head(50).style\
        .background_gradient(subset=['total_traffic'], cmap='Blues')\
        .background_gradient(subset=['avg_traffic'], cmap='Greens')\
        .format({'total_traffic': '{:,.0f}', 'avg_traffic': '{:,.2f}'})

    st.dataframe(styled_df, use_container_width=True, height=400)

    # Pie Chart
    st.markdown("### 📊 Traffic Distribution by Sensor Type")

    by_type = df[df['district'] == 'ALL'].groupby('element_type')['total_traffic'].sum().reset_index()
    by_type = by_type[by_type['element_type'] != 'ALL']

    if len(by_type) > 0:
        fig, ax = plt.subplots(figsize=(8, 8))
        fig.patch.set_facecolor('#f8f9fa')

        colors = ['#667eea', '#f093fb', '#43e97b']
        explode = [0.05] * len(by_type)

        wedges, texts, autotexts = ax.pie(
            by_type['total_traffic'],
            labels=by_type['element_type'],
            autopct='%1.1f%%',
            colors=colors[:len(by_type)],
            explode=explode,
            shadow=True,
            textprops={'fontsize': 12, 'fontweight': 'bold'}
        )

        ax.set_title('Traffic Distribution by Sensor Type', fontsize=16, fontweight='bold', pad=20)
        st.pyplot(fig)

    st.markdown("""
    <div class="insight-box">
        <h3 style="margin-top: 0;">💡 Key Insights</h3>
        <ul style="font-size: 1.05rem; line-height: 1.8;">
            <li><strong>Urban (URB)</strong> sensors account for the majority of total traffic, showing that congestion is mainly an urban problem.</li>
            <li><strong>Highway (M30)</strong> sensors have much higher average traffic per reading, indicating intense but concentrated flows.</li>
            <li>Weekdays generate significantly more traffic than weekends, reflecting commuting patterns.</li>
            <li><strong>'ALL'</strong> values represent aggregated totals across that dimension</li>
            <li><strong>CUBE</strong> enables fast drill-down from city-level summaries to specific sensor types, districts, and days without rewriting queries.</li>
        </ul>
    </div>
    """, unsafe_allow_html=True)


# =============================================================================
# Q3: MONTHLY TRENDS
# =============================================================================

def page_q3():
    st.markdown(
        '<h1><span style="color: inherit; -webkit-text-fill-color: initial;">📈</span> Q3: Monthly Traffic Trends</h1>',
        unsafe_allow_html=True)

    st.markdown("""
    <div class="question-box">
        <h3 style="margin-top: 0;">❓ השאלה / Question</h3>
        <p style="font-size: 1.1rem; margin: 10px 0;"><strong>כיצד השתנתה התנועה מחודש לחודש? מה אחוז השינוי?</strong></p>
        <p style="font-size: 1rem; color: #666;">How did traffic change month over month? What's the growth rate?</p>
    </div>
    """, unsafe_allow_html=True)

    df = load_table("q3_monthly_trend")

    with st.expander("🔍 View SQL Query & Techniques"):
        st.code("""
WITH monthly AS (
    SELECT 
        DATE_TRUNC('month', e.entry_date) AS month,
        s.element_type,
        SUM(e.traffic_intensity) AS monthly_traffic,
        COUNT(*) AS num_readings
    FROM events e
    JOIN sensors s ON e.sensor_id = s.id
    GROUP BY DATE_TRUNC('month', e.entry_date), s.element_type
)
SELECT 
    month, element_type, monthly_traffic, num_readings,
    LAG(monthly_traffic) OVER(PARTITION BY element_type ORDER BY month) AS prev_month,
    ROUND(100.0 * (monthly_traffic - LAG(monthly_traffic) 
          OVER(PARTITION BY element_type ORDER BY month)) / 
          NULLIF(LAG(monthly_traffic) OVER(...), 0), 2) AS growth_pct
FROM monthly
        """, language="sql")

        st.markdown("""
        <div style="margin-top: 15px;">
            <span class="tech-badge">CTE</span>
            <span class="tech-badge">⭐ LAG()</span>
            <span class="tech-badge">PARTITION BY</span>
            <span class="tech-badge">ORDER BY</span>
            <span class="tech-badge">Growth Rate</span>
        </div>
        """, unsafe_allow_html=True)

    st.markdown("---")

    # Results Table with Growth Colors
    st.markdown("### 📋 Monthly Data with Growth Rate")

    def style_growth(val):
        if pd.isna(val):
            return ''
        elif val > 5:
            return 'background-color: #43e97b; color: white; font-weight: bold'
        elif val > 0:
            return 'background-color: #a8e6cf'
        elif val < -5:
            return 'background-color: #f5576c; color: white; font-weight: bold'
        elif val < 0:
            return 'background-color: #ffb3b3'
        return ''

    styled_df = df.style.applymap(style_growth, subset=['growth_pct'])\
        .format({'monthly_traffic': '{:,.0f}', 'growth_pct': '{:+.2f}%'})

    st.dataframe(styled_df, use_container_width=True)

    st.markdown("---")

    # INTERACTIVE CHART
    st.markdown("### 📊 Interactive Trend Chart")

    col1, col2 = st.columns([1, 4])

    with col1:
        st.markdown("**🎛️ Filters**")
        sensor_types = df['element_type'].unique().tolist()
        selected_type = st.selectbox("Sensor Type:", ["All Types"] + sensor_types)
        show_markers = st.checkbox("Show Data Points", value=True)
        show_grid = st.checkbox("Show Grid", value=True)

    with col2:
        if selected_type != "All Types":
            plot_df = df[df['element_type'] == selected_type]
        else:
            plot_df = df

        fig, ax = plt.subplots(figsize=(12, 6))
        fig.patch.set_facecolor('#f8f9fa')
        ax.set_facecolor('#f8f9fa')

        colors = {'M30': '#667eea', 'URB': '#f093fb', 'other': '#43e97b'}

        for stype in plot_df['element_type'].unique():
            subset = plot_df[plot_df['element_type'] == stype]
            marker = 'o' if show_markers else ''
            ax.plot(range(len(subset)), subset['monthly_traffic'],
                   marker=marker, label=stype, linewidth=3, markersize=8,
                   color=colors.get(stype, '#999'))
            ax.fill_between(range(len(subset)), subset['monthly_traffic'],
                           alpha=0.2, color=colors.get(stype, '#999'))

        ax.set_xlabel('Month', fontsize=12, fontweight='bold')
        ax.set_ylabel('Monthly Traffic', fontsize=12, fontweight='bold')
        ax.set_title('📈 Monthly Traffic Trend', fontsize=16, fontweight='bold', pad=20)
        ax.legend(title='Sensor Type', fontsize=10)

        if show_grid:
            ax.grid(True, alpha=0.3)

        plt.tight_layout()
        st.pyplot(fig)

    st.markdown("""
    <div class="insight-box">
        <h3 style="margin-top: 0;">💡 Key Insights</h3>
        <ul style="font-size: 1.05rem; line-height: 1.8;">
            <li><strong style="color: #43e97b;">Green</strong> = Traffic increased from previous month</li>
            <li><strong style="color: #f5576c;">Red</strong> = Traffic decreased from previous month</li>
            <li>All sensor types show a clear seasonal pattern: traffic goes down a lot in August (M30 −22.7%, URB −24.3%, other −27.6%) and then goes up again in September and October. This happens because of summer holidays and people going back to work and school.</li>
            <li><strong>Urban (URB)</strong> sensors have the most traffic overall and strongly affect the city’s total traffic. URB traffic is always the highest each month, and its big increase in September (+42.6%) causes most of the total traffic growth in the city.</li>
            <li><strong>Highway (M30)</strong> traffic is more stable during the year, but it still follows the seasons. It drops in August and then rises again in September (+30.9%), which shows normal work commuting patterns and not vacation travel</li>
            <li><strong>Other</strong> sensors change the most from month to month. They have very big increases and drops (for example +66.9% in September and −27.6% in August), which means they are affected more by local events or specific areas.</li>
            <li>Looking at growth rates helps us see changes that are not clear from total numbers alone. Even though URB always has the highest traffic, the growth percentages show when people’s movement in the city changes the most.</li>
        </ul>
    </div>
    """, unsafe_allow_html=True)


# =============================================================================
# Q4: DISTRICT RANKING
# =============================================================================

def page_q4():
    st.markdown(
        '<h1><span style="color: inherit; -webkit-text-fill-color: initial;">🏆</span> Q4: District Ranking</h1>',
        unsafe_allow_html=True)

    st.markdown("""
    <div class="question-box">
        <h3 style="margin-top: 0;">❓ השאלה / Question</h3>
        <p style="font-size: 1.1rem; margin: 10px 0;"><strong>אילו מחוזות הם העמוסים ביותר? מה האחוז המצטבר?</strong></p>
        <p style="font-size: 1rem; color: #666;">Which districts are busiest? What's the cumulative percentage?</p>
    </div>
    """, unsafe_allow_html=True)

    df = load_table("q4_district_ranking")

    with st.expander("🔍 View SQL Query & Techniques"):
        st.code("""
SELECT 
    CAST(s.district AS INTEGER) AS district,
    SUM(e.traffic_intensity) AS total_traffic,
    COUNT(*) AS num_readings,
    COUNT(DISTINCT e.sensor_id) AS num_sensors,
    ROUND(100.0 * SUM(e.traffic_intensity) / 
          SUM(SUM(e.traffic_intensity)) OVER(), 2) AS pct_of_total,
    ROUND(100.0 * SUM(SUM(e.traffic_intensity)) 
          OVER(ORDER BY SUM(e.traffic_intensity) DESC) / 
          SUM(SUM(e.traffic_intensity)) OVER(), 2) AS cumulative_pct
FROM events e
JOIN sensors s ON e.sensor_id = s.id
GROUP BY s.district
HAVING SUM(e.traffic_intensity) > 0
ORDER BY total_traffic DESC
        """, language="sql")

        st.markdown("""
        <div style="margin-top: 15px;">
            <span class="tech-badge">⭐ Nested Windows</span>
            <span class="tech-badge">Running Total</span>
            <span class="tech-badge">HAVING</span>
            <span class="tech-badge">Cumulative %</span>
        </div>
        """, unsafe_allow_html=True)

    st.markdown("---")

    # TOP 3 Podium
    st.markdown("### 🥇 Top 3 Districts")

    top3 = df.head(3)
    cols = st.columns([1, 1.2, 1])

    if len(top3) >= 3:
        # Silver (2nd place)
        with cols[0]:
            row = top3.iloc[1]
            st.markdown(f"""
            <div style="text-align: center; margin-top: 30px;">
                <div class="medal-silver">🥈</div>
                <div style="background: linear-gradient(135deg, #C0C0C0, #A8A8A8); 
                            border-radius: 15px; padding: 20px; color: white;">
                    <h2 style="margin: 0; color: white;">District {int(row['district'])}</h2>
                    <p style="font-size: 1.5rem; font-weight: bold; margin: 10px 0;">{row['total_traffic']:,.0f}</p>
                    <p style="opacity: 0.9;">{row['pct_of_total']:.1f}% of total</p>
                </div>
            </div>
            """, unsafe_allow_html=True)

        # Gold (1st place)
        with cols[1]:
            row = top3.iloc[0]
            st.markdown(f"""
            <div style="text-align: center;">
                <div class="medal-gold">🥇</div>
                <div style="background: linear-gradient(135deg, #FFD700, #FFA500); 
                            border-radius: 15px; padding: 25px; color: white; 
                            box-shadow: 0 10px 40px rgba(255, 215, 0, 0.4);">
                    <h2 style="margin: 0; color: white; font-size: 1.8rem;">District {int(row['district'])}</h2>
                    <p style="font-size: 2rem; font-weight: bold; margin: 10px 0;">{row['total_traffic']:,.0f}</p>
                    <p style="opacity: 0.9; font-size: 1.1rem;">{row['pct_of_total']:.1f}% of total</p>
                </div>
            </div>
            """, unsafe_allow_html=True)

        # Bronze (3rd place)
        with cols[2]:
            row = top3.iloc[2]
            st.markdown(f"""
            <div style="text-align: center; margin-top: 50px;">
                <div class="medal-bronze">🥉</div>
                <div style="background: linear-gradient(135deg, #CD7F32, #A0522D); 
                            border-radius: 15px; padding: 18px; color: white;">
                    <h2 style="margin: 0; color: white;">District {int(row['district'])}</h2>
                    <p style="font-size: 1.3rem; font-weight: bold; margin: 10px 0;">{row['total_traffic']:,.0f}</p>
                    <p style="opacity: 0.9;">{row['pct_of_total']:.1f}% of total</p>
                </div>
            </div>
            """, unsafe_allow_html=True)

    st.markdown("---")

    # Full Table
    st.markdown("### 📋 Complete Ranking")

    styled_df = df.style\
        .background_gradient(subset=['total_traffic'], cmap='YlOrRd')\
        .background_gradient(subset=['cumulative_pct'], cmap='Greens')\
        .format({
            'total_traffic': '{:,.0f}',
            'pct_of_total': '{:.2f}%',
            'cumulative_pct': '{:.2f}%'
        })

    st.dataframe(styled_df, use_container_width=True)

    st.markdown("---")

    # Charts
    st.markdown("### 📊 Visualization (Matplotlib)")

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(16, 6))
    fig.patch.set_facecolor('#f8f9fa')

    # Bar Chart
    ax1.set_facecolor('#f8f9fa')
    top_10 = df.head(10)
    colors = plt.cm.YlOrRd(np.linspace(0.3, 0.9, len(top_10)))

    bars = ax1.barh(top_10['district'].astype(str), top_10['total_traffic'],
                    color=colors, edgecolor='white', linewidth=2)
    ax1.set_xlabel('Total Traffic', fontsize=12, fontweight='bold')
    ax1.set_ylabel('District', fontsize=12, fontweight='bold')
    ax1.set_title('🏆 Top 10 Districts by Traffic', fontsize=14, fontweight='bold', pad=15)
    ax1.invert_yaxis()

    for bar, val in zip(bars, top_10['total_traffic']):
        ax1.text(val + val*0.01, bar.get_y() + bar.get_height()/2,
                f'{val:,.0f}', va='center', fontsize=9, fontweight='bold')

    # Pareto Chart
    ax2.set_facecolor('#f8f9fa')
    ax2.plot(range(len(df)), df['cumulative_pct'],
             marker='o', color='#667eea', linewidth=3, markersize=6)
    ax2.fill_between(range(len(df)), df['cumulative_pct'], alpha=0.3, color='#667eea')
    ax2.axhline(y=80, color='#f5576c', linestyle='--', linewidth=2, label='80% Threshold')
    ax2.set_xlabel('District (Ranked)', fontsize=12, fontweight='bold')
    ax2.set_ylabel('Cumulative %', fontsize=12, fontweight='bold')
    ax2.set_title('📊 Pareto Analysis (80/20 Rule)', fontsize=14, fontweight='bold', pad=15)
    ax2.legend(fontsize=10)
    ax2.grid(True, alpha=0.3)

    plt.tight_layout()
    st.pyplot(fig)

    # Pareto Insight
    pareto_80 = df[df['cumulative_pct'] <= 80]
    st.success(f"📊 **Pareto Analysis:** Only **{len(pareto_80)} districts** ({len(pareto_80)/len(df)*100:.0f}%) account for **80%** of total traffic!")

    st.markdown("""
        <div class="insight-box">
            <h3 style="margin-top: 0;">💡 Key Insights</h3>
            <ul style="font-size: 1.05rem; line-height: 1.8;">
                <li>Traffic is highly concentrated in a small number of districts: District 15 alone accounts for ~10% of all traffic, making it the single busiest district in the city.</li>
                <li>Top 3 districts generate over 26% of total traffic, showing that congestion is not evenly distributed across Madrid but focused in key areas.</li>
                <li>Top 12 districts (57% of districts) account for ~80% of total traffic, clearly confirming the Pareto (80/20) principle in urban mobility.</li>
                <li>Many districts have very low traffic compared to the top ones. Each of the lowest districts adds less than 1% to the total traffic, so improving traffic in only a few important districts can make the biggest difference for the whole city.</li>
            </ul>
        </div>
        """, unsafe_allow_html=True)


# =============================================================================
# Q5: WEEKDAY VS WEEKEND
# =============================================================================

def page_q5():
    st.markdown(
        '<h1><span style="color: inherit; -webkit-text-fill-color: initial;">📅</span> Q5: Weekday vs Weekend Analysis</h1>',
        unsafe_allow_html=True)

    st.markdown("""
    <div class="question-box">
        <h3 style="margin-top: 0;">❓ השאלה / Question</h3>
        <p style="font-size: 1.1rem; margin: 10px 0;"><strong>האם התנועה גבוהה יותר בימי חול או בסוף שבוע?</strong></p>
        <p style="font-size: 1rem; color: #666;">Is traffic higher on weekdays or weekends? How does it vary by hour?</p>
    </div>
    """, unsafe_allow_html=True)

    df = load_table("q5_weekday_weekend")

    with st.expander("🔍 View SQL Query & Techniques"):
        st.code("""
SELECT 
    s.element_type,
    CASE WHEN EXTRACT(DOW FROM e.entry_date) IN (0, 6) 
         THEN 'Weekend' ELSE 'Weekday' END AS day_type,
    EXTRACT(HOUR FROM e.entry_date) AS hour,
    ROUND(AVG(e.traffic_intensity), 2) AS avg_traffic,
    COUNT(*) AS num_readings,
    ROUND(AVG(AVG(e.traffic_intensity)) OVER(PARTITION BY s.element_type), 2) AS type_avg
FROM events e
JOIN sensors s ON e.sensor_id = s.id
GROUP BY s.element_type, day_type, EXTRACT(HOUR FROM e.entry_date)
HAVING AVG(e.traffic_intensity) > 10
        """, language="sql")

        st.markdown("""
        <div style="margin-top: 15px;">
            <span class="tech-badge">CASE WHEN</span>
            <span class="tech-badge">⭐ Nested Windows</span>
            <span class="tech-badge">PARTITION BY</span>
            <span class="tech-badge">HAVING</span>
        </div>
        """, unsafe_allow_html=True)

    st.markdown("---")

    # Summary Comparison
    st.markdown("### ⚖️ Weekday vs Weekend Comparison")

    weekday_avg = df[df['day_type'] == 'Weekday']['avg_traffic'].mean()
    weekend_avg = df[df['day_type'] == 'Weekend']['avg_traffic'].mean()
    diff_pct = ((weekday_avg - weekend_avg) / weekend_avg) * 100 if weekend_avg > 0 else 0

    col1, col2, col3 = st.columns(3)

    with col1:
        st.markdown(f"""
        <div style="background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); 
                    border-radius: 15px; padding: 25px; color: white; text-align: center;">
            <div style="font-size: 2rem;">📅</div>
            <h3 style="color: white; margin: 10px 0;">Weekday</h3>
            <p style="font-size: 2rem; font-weight: bold; margin: 0;">{weekday_avg:,.0f}</p>
            <p style="opacity: 0.8;">Avg Traffic</p>
        </div>
        """, unsafe_allow_html=True)

    with col2:
        color = "#43e97b" if diff_pct > 0 else "#f5576c"
        arrow = "↑" if diff_pct > 0 else "↓"
        st.markdown(f"""
        <div style="background: {color}; border-radius: 15px; padding: 25px; color: white; text-align: center;">
            <div style="font-size: 2rem;">{arrow}</div>
            <h3 style="color: white; margin: 10px 0;">Difference</h3>
            <p style="font-size: 2rem; font-weight: bold; margin: 0;">{abs(diff_pct):.1f}%</p>
            <p style="opacity: 0.8;">{"Higher" if diff_pct > 0 else "Lower"} on Weekdays</p>
        </div>
        """, unsafe_allow_html=True)

    with col3:
        st.markdown(f"""
        <div style="background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%); 
                    border-radius: 15px; padding: 25px; color: white; text-align: center;">
            <div style="font-size: 2rem;">🎉</div>
            <h3 style="color: white; margin: 10px 0;">Weekend</h3>
            <p style="font-size: 2rem; font-weight: bold; margin: 0;">{weekend_avg:,.0f}</p>
            <p style="opacity: 0.8;">Avg Traffic</p>
        </div>
        """, unsafe_allow_html=True)

    st.markdown("---")

    # INTERACTIVE CHART #2
    st.markdown("### 📊 Interactive Hourly Pattern")

    col1, col2 = st.columns([1, 4])

    with col1:
        st.markdown("**🎛️ Filters**")
        selected_type = st.selectbox("Sensor Type:", df['element_type'].unique(), key="q5_type")
        selected_day = st.radio("Day Type:", ["Both", "Weekday", "Weekend"], key="q5_day")
        chart_type = st.selectbox("Chart Style:", ["Line", "Area", "Bar"])

    with col2:
        plot_df = df[df['element_type'] == selected_type]
        if selected_day != "Both":
            plot_df = plot_df[plot_df['day_type'] == selected_day]

        fig, ax = plt.subplots(figsize=(12, 6))
        fig.patch.set_facecolor('#f8f9fa')
        ax.set_facecolor('#f8f9fa')

        colors = {'Weekday': '#667eea', 'Weekend': '#f5576c'}

        for day_type in plot_df['day_type'].unique():
            subset = plot_df[plot_df['day_type'] == day_type].sort_values('hour')
            color = colors.get(day_type, '#999')

            if chart_type == "Line":
                ax.plot(subset['hour'], subset['avg_traffic'],
                       marker='o', label=day_type, linewidth=3, markersize=8, color=color)
            elif chart_type == "Area":
                ax.fill_between(subset['hour'], subset['avg_traffic'],
                               alpha=0.5, label=day_type, color=color)
                ax.plot(subset['hour'], subset['avg_traffic'], linewidth=2, color=color)
            else:
                offset = -0.2 if day_type == 'Weekday' else 0.2
                ax.bar(subset['hour'] + offset, subset['avg_traffic'],
                      width=0.4, label=day_type, color=color, alpha=0.8)

        ax.set_xlabel('Hour of Day', fontsize=12, fontweight='bold')
        ax.set_ylabel('Average Traffic', fontsize=12, fontweight='bold')
        ax.set_title(f'📅 Hourly Pattern - {selected_type}', fontsize=16, fontweight='bold', pad=15)
        ax.legend(title='Day Type', fontsize=10)
        ax.set_xticks(range(0, 24, 2))
        ax.grid(True, alpha=0.3)

        plt.tight_layout()
        st.pyplot(fig)

    st.markdown("""
    <div class="insight-box">
        <h3 style="margin-top: 0;">💡 Key Insights</h3>
        <ul style="font-size: 1.05rem; line-height: 1.8;">
            <li>Traffic is higher on weekdays than on weekends: on average, weekdays have about 25.6% more traffic, which shows that most traffic comes from people going to work and school.</li>
            <li><strong>Weekdays</strong> have clear rush hours: for all sensor types, traffic is highest in the morning (7–9) and afternoon (16–19),matching work and school schedules.</li>
            <li><strong>Weekend</strong> traffic is more relaxed and spread out: traffic is more even during the day, with peaks around midday and early evening, and no strong rush hours.</li>
            <li><strong>Highway (M30)</strong> sensors show the biggest difference: on weekdays there are strong rush-hour peaks, but on weekends traffic is much flatter, meaning fewer commuters and more leisure trips.</li>
            <li><strong>Urban (URB)</strong> sensors stay busy even on weekends: traffic is lower than weekdays, but still high during most hours because of shopping, leisure, and city activities.</li>
            <li><strong>Other</strong> sensors change a lot by hour and day: their traffic patterns are less regular, showing local movements and mixed activities, not only commuting.</li>
            <li>Hourly data explains behavior, not just volume: looking at traffic by hour helps us understand why weekdays are busier — people move at the same times, not just in larger numbers.</li>
        </ul>
    </div>
    """, unsafe_allow_html=True)


# =============================================================================
# Q6: SENSOR PERFORMANCE
# =============================================================================

def page_q6():
    st.markdown(
        '<h1><span style="color: inherit; -webkit-text-fill-color: initial;">🎯</span> Q6: Sensor Performance Analysis</h1>',
        unsafe_allow_html=True)

    st.markdown("""
    <div class="question-box">
        <h3 style="margin-top: 0;">❓ השאלה / Question</h3>
        <p style="font-size: 1.1rem; margin: 10px 0;"><strong>אילו חיישנים מראים ביצועים גבוהים/נמוכים ביותר?</strong></p>
        <p style="font-size: 1rem; color: #666;">Which sensors have highest/lowest average traffic?</p>
    </div>
    """, unsafe_allow_html=True)

    df = load_table("q6_sensor_performance")

    with st.expander("🔍 View SQL Query & Techniques"):
        st.code("""
WITH sensor_stats AS (
    SELECT 
        s.id AS sensor_id, s.name,
        CAST(s.district AS INTEGER) AS district,
        s.element_type,
        ROUND(AVG(e.traffic_intensity), 2) AS avg_traffic,
        COUNT(*) AS num_readings,
        NTILE(10) OVER(ORDER BY AVG(e.traffic_intensity)) AS decile
    FROM events e
    JOIN sensors s ON e.sensor_id = s.id
    GROUP BY s.id, s.name, s.district, s.element_type
)
SELECT * FROM sensor_stats
WHERE decile = 1 OR decile = 10
        """, language="sql")

        st.markdown("""
        <div style="margin-top: 15px;">
            <span class="tech-badge">CTE</span>
            <span class="tech-badge">⭐ NTILE()</span>
            <span class="tech-badge">Percentile</span>
            <span class="tech-badge">GROUP BY</span>
        </div>
        """, unsafe_allow_html=True)

    st.markdown("---")

    # Top vs Bottom Tables
    top_sensors = df[df['decile'] == 10].head(10)
    bottom_sensors = df[df['decile'] == 1].head(10)

    col1, col2 = st.columns(2)

    with col1:
        st.markdown("""
        <div style="background: linear-gradient(135deg, #43e97b 0%, #38f9d7 100%); 
                    border-radius: 15px 15px 0 0; padding: 15px; text-align: center;">
            <h3 style="color: white; margin: 0;">🔝 Top Performers (Decile 10)</h3>
        </div>
        """, unsafe_allow_html=True)

        st.dataframe(
            top_sensors[['sensor_id', 'name', 'district', 'element_type', 'avg_traffic']]\
                .style.background_gradient(subset=['avg_traffic'], cmap='Greens')\
                .format({'avg_traffic': '{:,.0f}'}),
            use_container_width=True,
            height=350
        )

    with col2:
        st.markdown("""
        <div style="background: linear-gradient(135deg, #f5576c 0%, #f093fb 100%); 
                    border-radius: 15px 15px 0 0; padding: 15px; text-align: center;">
            <h3 style="color: white; margin: 0;">🔻 Bottom Performers (Decile 1)</h3>
        </div>
        """, unsafe_allow_html=True)

        st.dataframe(
            bottom_sensors[['sensor_id', 'name', 'district', 'element_type', 'avg_traffic']]\
                .style.background_gradient(subset=['avg_traffic'], cmap='Reds')\
                .format({'avg_traffic': '{:,.0f}'}),
            use_container_width=True,
            height=350
        )

    st.markdown("---")

    # Comparison Chart (SEABORN)
    st.markdown("### 📊 Visualization (Seaborn)")

    fig, ax = plt.subplots(figsize=(14, 6))
    fig.patch.set_facecolor('#f8f9fa')
    ax.set_facecolor('#f8f9fa')

    comparison = pd.concat([
        top_sensors.head(5).assign(category='Top 5'),
        bottom_sensors.head(5).assign(category='Bottom 5')
    ])

    sns.barplot(
        data=comparison,
        x='sensor_id',
        y='avg_traffic',
        hue='category',
        palette={'Top 5': '#43e97b', 'Bottom 5': '#f5576c'},
        ax=ax,
        edgecolor='white',
        linewidth=2
    )

    ax.set_xlabel('Sensor ID', fontsize=12, fontweight='bold')
    ax.set_ylabel('Average Traffic', fontsize=12, fontweight='bold')
    ax.set_title('🎯 Top 5 vs Bottom 5 Sensors', fontsize=16, fontweight='bold', pad=15)
    ax.legend(title='Category', fontsize=10)
    plt.xticks(rotation=45, ha='right')

    plt.tight_layout()
    st.pyplot(fig)

    st.markdown("""
    <div class="insight-box">
        <h3 style="margin-top: 0;">💡 Key Insights</h3>
        <ul style="font-size: 1.05rem; line-height: 1.8;">
            <li>Only a few sensors handle very high traffic: the top 10% of sensors (Decile 10) are mostly M30 highway sensors, with average traffic above 3,500–4,000 vehicles per reading, meaning they are placed on very busy main roads.</li>
            <li><strong>High-traffic</strong> sensors are located in specific districts: many of the strongest sensors are in districts 4 and 15, which suggests these areas are important commuting routes or traffic bottlenecks, not random busy places.</li>
            <li><strong>Low-traffic</strong> sensors are mostly urban (URB) sensors: the lowest 10% of sensors (Decile 1) have very low average traffic (around 44–45 vehicles), showing they are probably on small local streets or quiet areas.</li>
            <li>The difference between sensors is very large: traffic at the busiest sensors is almost 100 times higher than at the least busy ones, which shows traffic is not evenly spread across the city.</li>
            <li>This ranking is useful for planning and monitoring: it helps identify which sensors are critical for traffic monitoring, and which sensors may need to be checked, moved, or analyzed differently because they always show very low traffic.</li>
        </ul>
    </div>
    """, unsafe_allow_html=True)


# =============================================================================
# SAMPLE DATA
# =============================================================================

def page_sample_data():
    st.markdown('<h1><span style="color: inherit; -webkit-text-fill-color: initial;">📋</span> Sample Data Tables</h1>',
                unsafe_allow_html=True)

    st.markdown("""
    <div style="background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); 
                border-radius: 15px; padding: 20px; color: white; margin-bottom: 20px;">
        <h3 style="color: white; margin: 0;">📊 Representative Samples</h3>
        <p style="opacity: 0.9; margin: 10px 0 0 0;">
            These are stratified samples from the original big data tables, showing good distribution across the data.
        </p>
    </div>
    """, unsafe_allow_html=True)

    # Events
    st.markdown("### 📊 Events Sample")

    try:
        events_df = load_table("sample_events")

        col1, col2, col3 = st.columns(3)
        with col1:
            st.metric("Rows", len(events_df))
        with col2:
            st.metric("Columns", len(events_df.columns))
        with col3:
            st.metric("Sensors", events_df['sensor_id'].nunique())

        numeric_cols = events_df.select_dtypes(include=[np.number]).columns.tolist()
        styled = events_df.style
        if 'traffic_intensity' in numeric_cols:
            styled = styled.background_gradient(subset=['traffic_intensity'], cmap='YlOrRd')
        if 'sensor_occupancy' in numeric_cols:
            styled = styled.background_gradient(subset=['sensor_occupancy'], cmap='Blues')

        st.dataframe(styled, use_container_width=True, height=400)
    except Exception as e:
        st.error(f"Error: {e}")

    st.markdown("---")

    # Sensors
    st.markdown("### 🔧 Sensors Sample")

    try:
        sensors_df = load_table("sample_sensors")

        col1, col2, col3 = st.columns(3)
        with col1:
            st.metric("Rows", len(sensors_df))
        with col2:
            st.metric("Columns", len(sensors_df.columns))
        with col3:
            if 'element_type' in sensors_df.columns:
                st.metric("Types", sensors_df['element_type'].nunique())

        styled = sensors_df.style
        if 'district' in sensors_df.columns:
            styled = styled.background_gradient(subset=['district'], cmap='Spectral')

        st.dataframe(styled, use_container_width=True, height=400)
    except Exception as e:
        st.error(f"Error: {e}")


# =============================================================================
# FEEDBACK
# =============================================================================

def page_feedback():
    st.markdown('<h1><span style="color: inherit; -webkit-text-fill-color: initial;">💬</span> Feedback & Comments</h1>',
                unsafe_allow_html=True)

    st.markdown("""
    <div style="background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); 
                border-radius: 20px; padding: 30px; color: white; text-align: center; margin-bottom: 30px;">
        <div style="font-size: 3rem; margin-bottom: 15px;">💭</div>
        <h2 style="color: white; margin: 0;">We Value Your Feedback!</h2>
        <p style="opacity: 0.9; margin: 15px 0 0 0; font-size: 1.1rem;">
            Help us improve this dashboard by sharing your thoughts and suggestions.
        </p>
    </div>
    """, unsafe_allow_html=True)

    col1, col2 = st.columns(2)

    with col1:
        st.markdown("### ✍️ Submit Feedback")

        with st.form("feedback_form", clear_on_submit=True):
            name = st.text_input("👤 Your Name (optional)", placeholder="Enter your name...")

            rating = st.select_slider(
                "⭐ Rating",
                options=[1, 2, 3, 4, 5],
                value=5,
                format_func=lambda x: "⭐" * x
            )

            comment = st.text_area(
                "💭 Your Comments",
                placeholder="What did you like? Any suggestions for improvement?",
                height=150
            )

            submitted = st.form_submit_button("📤 Submit Feedback", use_container_width=True)

            if submitted:
                if comment.strip():
                    try:
                        conn = get_connection()
                        cursor = conn.cursor()
                        cursor.execute(
                            "INSERT INTO user_feedback (name, rating, comment) VALUES (?, ?, ?)",
                            (name if name else "Anonymous", rating, comment)
                        )
                        conn.commit()
                        st.success("✅ Thank you for your valuable feedback!")
                        st.balloons()
                    except Exception as e:
                        st.error(f"Error: {e}")
                else:
                    st.warning("⚠️ Please enter a comment before submitting.")

    with col2:
        st.markdown("### 📝 Previous Feedback")

        try:
            feedback_df = load_table("user_feedback")

            if len(feedback_df) > 0:
                for _, row in feedback_df.tail(10).iterrows():
                    stars = "⭐" * int(row['rating']) if pd.notna(row['rating']) else ""
                    name = row['name'] if pd.notna(row['name']) else "Anonymous"

                    st.markdown(f"""
                    <div style="background: white; border-radius: 15px; padding: 20px; margin: 15px 0;
                                box-shadow: 0 5px 20px rgba(0,0,0,0.1); border-left: 5px solid #667eea;">
                        <div style="display: flex; justify-content: space-between; align-items: center;">
                            <strong style="color: #333;">{name}</strong>
                            <span>{stars}</span>
                        </div>
                        <p style="color: #666; margin: 10px 0 0 0;">{row['comment']}</p>
                    </div>
                    """, unsafe_allow_html=True)
            else:
                st.info("🎯 No feedback yet. Be the first to share your thoughts!")
        except:
            st.info("🎯 No feedback yet. Be the first to share your thoughts!")


# =============================================================================
# MAIN
# =============================================================================

def main():
    page = render_sidebar()

    pages = {
        "🏠 Home": page_home,
        "⏰ Q1: Peak Hours": page_q1,
        "🧊 Q2: CUBE Analysis": page_q2,
        "📈 Q3: Monthly Trends": page_q3,
        "🏆 Q4: District Ranking": page_q4,
        "📅 Q5: Weekday vs Weekend": page_q5,
        "🎯 Q6: Sensor Performance": page_q6,
        "📋 Sample Data": page_sample_data,
        "💬 Feedback": page_feedback
    }

    if page in pages:
        pages[page]()

if __name__ == "__main__":
    main()