"""
SolarSizeKE — Kenya-Spec Universal Solar PV Sizing Tool
Streamlit Web Application
Version 2.0 | EPRA 2026 Compliant
"""

import streamlit as st
import pandas as pd
import numpy as np
import plotly.graph_objects as go
import plotly.express as px
from io import BytesIO
import json

# ═══════════════════════════════════════════════════════════════════
# PAGE CONFIG
# ═══════════════════════════════════════════════════════════════════
st.set_page_config(
    page_title="SolarSizeKE — Kenya Solar PV Sizing Tool",
    page_icon="☀️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ═══════════════════════════════════════════════════════════════════
# CUSTOM CSS
# ═══════════════════════════════════════════════════════════════════
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;700&family=Space+Mono:wght@400;700&display=swap');

    .main .block-container { padding-top: 1rem; max-width: 1200px; }

    /* Header */
    .app-header {
        background: linear-gradient(135deg, #141E30 0%, #1A2744 100%);
        border: 1px solid #1E3050;
        border-radius: 16px;
        padding: 20px 28px;
        margin-bottom: 20px;
        display: flex;
        align-items: center;
        gap: 16px;
    }
    .app-header .logo {
        width: 48px; height: 48px;
        background: linear-gradient(135deg, #F5A623, #E8891C);
        border-radius: 12px;
        display: flex; align-items: center; justify-content: center;
        font-size: 24px; flex-shrink: 0;
    }
    .app-header .title { font-family: 'DM Sans', sans-serif; font-size: 22px; font-weight: 700; color: #E8ECF1; }
    .app-header .title span { color: #F5A623; }
    .app-header .subtitle { font-size: 12px; color: #6B7FA3; letter-spacing: 1px; text-transform: uppercase; }

    /* Metric Cards */
    .metric-card {
        background: linear-gradient(135deg, #141E30 0%, #1A2744 100%);
        border: 1px solid #1E3050;
        border-radius: 14px;
        padding: 18px;
        text-align: center;
    }
    .metric-card.gold { border-color: #F5A623; box-shadow: 0 0 15px rgba(245,166,35,0.1); }
    .metric-value {
        font-family: 'Space Mono', monospace;
        font-size: 28px; font-weight: 700; color: #F5A623;
        line-height: 1.2;
    }
    .metric-value.green { color: #27AE60; }
    .metric-value.blue { color: #3498DB; }
    .metric-value.red { color: #E74C3C; }
    .metric-label {
        font-size: 11px; color: #6B7FA3;
        text-transform: uppercase; letter-spacing: 0.8px;
        margin-top: 4px;
    }

    /* Section Headers */
    .section-header {
        font-family: 'DM Sans', sans-serif;
        font-size: 13px; text-transform: uppercase;
        letter-spacing: 1.5px; color: #F5A623;
        font-weight: 700; margin: 20px 0 12px;
        display: flex; align-items: center; gap: 8px;
    }

    /* Result rows */
    .result-card {
        background: linear-gradient(135deg, #141E30 0%, #1A2744 100%);
        border: 1px solid #1E3050;
        border-radius: 14px;
        padding: 16px 20px;
        margin-bottom: 12px;
    }
    .result-row {
        display: flex; justify-content: space-between;
        align-items: center; padding: 8px 0;
        border-bottom: 1px solid #1E3050;
        font-size: 14px;
    }
    .result-row:last-child { border-bottom: none; }
    .result-label { color: #8B9DC3; }
    .result-value { font-family: 'Space Mono', monospace; color: #E8ECF1; font-weight: 600; }
    .result-value.gold { color: #F5A623; }
    .result-value.green { color: #27AE60; }
    .result-value.red { color: #E74C3C; }

    /* Compliance */
    .checklist-item {
        display: flex; align-items: center; gap: 10px;
        padding: 8px 0; border-bottom: 1px solid #1E3050;
        font-size: 13px; color: #E8ECF1;
    }
    .check-icon {
        width: 22px; height: 22px; border-radius: 6px;
        border: 2px solid #27AE60; display: flex;
        align-items: center; justify-content: center;
        color: #27AE60; font-size: 14px; flex-shrink: 0;
    }

    /* Tag */
    .tag {
        display: inline-block; padding: 3px 10px;
        border-radius: 6px; font-size: 11px; font-weight: 600;
        background: #1A2744; color: #F5A623;
    }

    /* Hide default streamlit styling for cleaner look */
    div[data-testid="stMetricValue"] { font-family: 'Space Mono', monospace !important; }
    .stTabs [data-baseweb="tab-list"] { gap: 4px; }
    .stTabs [data-baseweb="tab"] {
        background: #141E30; border-radius: 10px 10px 0 0;
        border: 1px solid #1E3050; padding: 10px 20px;
        font-family: 'DM Sans', sans-serif; font-weight: 600;
    }
    .stTabs [aria-selected="true"] { background: #1A2744; border-bottom: 2px solid #F5A623; }

    /* Sidebar styling */
    [data-testid="stSidebar"] { background: #0F1824; }
    [data-testid="stSidebar"] .stMarkdown { color: #E8ECF1; }
</style>
""", unsafe_allow_html=True)


# ═══════════════════════════════════════════════════════════════════
# DATA: APPLIANCE LIBRARY
# ═══════════════════════════════════════════════════════════════════
@st.cache_data
def get_appliance_library():
    data = [
        ("Lighting", "LED Bulb (7W)", 7, 1.0, 6),
        ("Lighting", "LED Bulb (12W)", 12, 1.0, 5),
        ("Lighting", "LED Tube (18W T8)", 18, 1.0, 8),
        ("Lighting", "LED Floodlight (50W)", 50, 1.0, 10),
        ("Lighting", "LED Floodlight (100W)", 100, 1.0, 10),
        ("Lighting", "LED Street Light (150W)", 150, 1.0, 12),
        ("Refrigeration", "Small Bar Fridge (Inverter)", 65, 3.0, 24),
        ("Refrigeration", "Household Fridge (Inverter 250L)", 120, 3.0, 24),
        ("Refrigeration", "Double-Door Fridge/Freezer (400L)", 180, 3.5, 24),
        ("Refrigeration", "Commercial Display Fridge (500L)", 250, 3.5, 18),
        ("Refrigeration", "Deep Freezer (300L)", 200, 3.5, 24),
        ("Refrigeration", "Walk-in Cold Room (Small)", 1500, 4.0, 18),
        ("Entertainment", "TV LED 32\"", 40, 1.0, 5),
        ("Entertainment", "TV LED 55\"", 80, 1.0, 5),
        ("Entertainment", "Satellite Decoder (DSTV/GoTV)", 25, 1.0, 6),
        ("Entertainment", "Sound System / Home Theater", 100, 2.0, 3),
        ("Entertainment", "Gaming Console", 150, 1.5, 3),
        ("Cooking", "Electric Pressure Cooker 6L", 1000, 1.0, 1.5),
        ("Cooking", "Electric Pressure Cooker 10L", 1200, 1.0, 2),
        ("Cooking", "Microwave Oven (20L)", 800, 2.0, 0.5),
        ("Cooking", "Electric Kettle (1.7L)", 1500, 1.0, 0.25),
        ("Cooking", "Induction Cooker (Single)", 2000, 1.5, 1),
        ("Cooking", "Induction Cooker (Double)", 3500, 1.5, 1.5),
        ("Cooking", "Commercial Electric Oven", 3000, 1.5, 4),
        ("Hot Water", "Instant Electric Shower (8kW)", 8000, 1.0, 0.5),
        ("Hot Water", "Instant Electric Shower (11kW)", 11000, 1.0, 0.5),
        ("Hot Water", "Solar-Backup Water Heater (3kW)", 3000, 1.0, 2),
        ("Hot Water", "Heat Pump Water Heater (1.5kW)", 1500, 2.5, 4),
        ("Laundry", "Washing Machine (7kg Front-Load)", 500, 3.0, 1),
        ("Laundry", "Washing Machine (12kg Commercial)", 800, 3.0, 4),
        ("Laundry", "Clothes Iron", 1200, 1.0, 0.5),
        ("HVAC", "Ceiling Fan", 65, 1.5, 8),
        ("HVAC", "Stand Fan", 50, 1.5, 6),
        ("HVAC", "Split AC 9000 BTU (1 Ton Inverter)", 900, 3.5, 8),
        ("HVAC", "Split AC 18000 BTU (1.5 Ton)", 1500, 3.5, 8),
        ("HVAC", "Split AC 24000 BTU (2 Ton)", 2200, 3.5, 8),
        ("ICT / Office", "Laptop Computer", 65, 1.0, 8),
        ("ICT / Office", "Desktop Computer + Monitor", 200, 1.5, 8),
        ("ICT / Office", "Laser Printer", 600, 3.0, 1),
        ("ICT / Office", "Inkjet Printer", 50, 2.0, 0.5),
        ("ICT / Office", "WiFi Router", 15, 1.0, 24),
        ("ICT / Office", "CCTV DVR + 4 Cameras", 60, 1.5, 24),
        ("ICT / Office", "Server (Small Tower)", 400, 2.0, 24),
        ("ICT / Office", "POS System (Terminal + Printer)", 100, 1.5, 12),
        ("Water Pumping", "Borehole Pump 0.5HP (Surface)", 370, 3.5, 4),
        ("Water Pumping", "Borehole Pump 1HP (Submersible)", 750, 4.0, 5),
        ("Water Pumping", "Borehole Pump 2HP (Submersible)", 1500, 4.0, 5),
        ("Water Pumping", "Borehole Pump 3HP (Submersible)", 2200, 4.5, 4),
        ("Water Pumping", "Borehole Pump 5HP (Submersible)", 3700, 5.0, 4),
        ("Water Pumping", "Booster Pump 0.5HP", 370, 3.0, 2),
        ("Water Pumping", "Irrigation Pump 7.5HP", 5500, 5.0, 6),
        ("Industrial", "3-Phase Motor 5HP", 3700, 5.0, 8),
        ("Industrial", "3-Phase Motor 10HP", 7500, 5.5, 8),
        ("Industrial", "3-Phase Motor 20HP", 15000, 6.0, 8),
        ("Industrial", "Welding Machine (200A)", 5000, 3.0, 4),
        ("Industrial", "Air Compressor (2HP)", 1500, 4.0, 4),
        ("Industrial", "Grain Mill (Small)", 3000, 4.5, 6),
        ("Industrial", "Grain Mill (Medium)", 7500, 5.0, 6),
        ("Industrial", "Cold Storage Compressor (5HP)", 3700, 4.5, 18),
        ("Security", "Electric Fence Energizer", 10, 1.0, 24),
        ("Security", "Security Lighting (LED 30W)", 30, 1.0, 12),
        ("Security", "Alarm System / Panel", 20, 1.5, 24),
        ("Telecom", "Cell Tower BTS (Rural)", 2000, 2.0, 24),
        ("Telecom", "WiFi Hotspot / ISP CPE", 20, 1.0, 24),
    ]
    return pd.DataFrame(data, columns=["Category", "Appliance", "Wattage_W", "Surge_Factor", "Hours_per_Day"])


@st.cache_data
def get_psh_data():
    data = [
        ("Nairobi", "Nairobi", -1.29, 5.0),
        ("Mombasa", "Mombasa", -4.05, 6.2),
        ("Kisumu", "Kisumu", -0.09, 5.4),
        ("Nakuru", "Nakuru", -0.30, 5.3),
        ("Eldoret", "Uasin Gishu", 0.51, 5.1),
        ("Lodwar", "Turkana", 3.12, 6.8),
        ("Garissa", "Garissa", -0.45, 6.5),
        ("Marsabit", "Marsabit", 2.33, 6.6),
        ("Nanyuki", "Laikipia", 0.01, 5.5),
        ("Malindi", "Kilifi", -3.22, 6.0),
        ("Thika", "Kiambu", -1.03, 5.1),
        ("Nyeri", "Nyeri", -0.42, 5.2),
        ("Machakos", "Machakos", -1.52, 5.3),
        ("Kitale", "Trans-Nzoia", 1.02, 5.0),
        ("Embu", "Embu", -0.54, 5.2),
        ("Meru", "Meru", 0.05, 5.4),
        ("Lamu", "Lamu", -2.27, 6.1),
        ("Wajir", "Wajir", 1.75, 6.4),
        ("Mandera", "Mandera", 3.94, 6.7),
        ("Kajiado", "Kajiado", -2.10, 5.6),
        ("Narok", "Narok", -1.08, 5.3),
        ("Voi", "Taita Taveta", -3.39, 5.8),
        ("Isiolo", "Isiolo", 0.35, 6.0),
        ("Moyale", "Marsabit", 3.52, 6.5),
    ]
    return pd.DataFrame(data, columns=["Region", "County", "Latitude", "PSH"])


TARIFF_DATA = [
    ("DC", "Domestic (0-100 kWh)", 12.00, 0, 5.80),
    ("DC", "Domestic (101-1500 kWh)", 15.80, 0, 5.80),
    ("DC", "Domestic (>1500 kWh)", 22.00, 0, 5.80),
    ("SC", "Small Commercial", 16.00, 0, 5.80),
    ("CI1", "Commercial/Industrial (11kV)", 12.50, 520, 5.80),
    ("CI2", "Commercial/Industrial (33kV)", 11.00, 480, 5.80),
    ("CI3", "Commercial/Industrial (66kV)", 10.10, 440, 5.80),
    ("CI4", "Commercial/Industrial (132kV+)", 9.20, 400, 5.80),
]


# ═══════════════════════════════════════════════════════════════════
# SESSION STATE INIT
# ═══════════════════════════════════════════════════════════════════
if "loads" not in st.session_state:
    st.session_state.loads = pd.DataFrame(columns=["Appliance", "Category", "Qty", "Wattage_W", "Surge_Factor", "Hours_per_Day"])

if "project_name" not in st.session_state:
    st.session_state.project_name = ""
if "client_name" not in st.session_state:
    st.session_state.client_name = ""


# ═══════════════════════════════════════════════════════════════════
# HELPER FUNCTIONS
# ═══════════════════════════════════════════════════════════════════
def fmt(n, decimals=0):
    if n is None or np.isnan(n): return "—"
    return f"{n:,.{decimals}f}"

def fmt_kes(n):
    return f"KES {fmt(n)}"

def compute_irr(cashflows, guess=0.1, max_iter=200, tol=1e-6):
    rate = guess
    for _ in range(max_iter):
        npv_val = sum(cf / (1 + rate) ** t for t, cf in enumerate(cashflows))
        dnpv = sum(-t * cf / (1 + rate) ** (t + 1) for t, cf in enumerate(cashflows) if t > 0)
        if abs(dnpv) < 1e-12: break
        rate -= npv_val / dnpv
        if abs(npv_val) < tol: break
    return rate


# ═══════════════════════════════════════════════════════════════════
# HEADER
# ═══════════════════════════════════════════════════════════════════
st.markdown("""
<div class="app-header">
    <div class="logo">☀️</div>
    <div>
        <div class="title">SolarSize<span>KE</span></div>
        <div class="subtitle">Kenya-Spec Universal Solar PV Sizing Engine • EPRA 2026 Compliant</div>
    </div>
</div>
""", unsafe_allow_html=True)


# ═══════════════════════════════════════════════════════════════════
# SIDEBAR: SYSTEM CONFIGURATION
# ═══════════════════════════════════════════════════════════════════
with st.sidebar:
    st.markdown("### ⚙️ System Configuration")

    st.session_state.project_name = st.text_input("Project Name", value=st.session_state.project_name, placeholder="e.g. Kiambu Residence")
    st.session_state.client_name = st.text_input("Client Name", value=st.session_state.client_name, placeholder="e.g. John Mwangi")

    st.markdown("---")

    system_type = st.selectbox("System Type", ["Off-Grid", "Grid-Tied", "Hybrid"], index=0)

    psh_df = get_psh_data()
    location_options = [f"{r['Region']}, {r['County']} — {r['PSH']} PSH" for _, r in psh_df.iterrows()]
    location_idx = st.selectbox("Location (PSH Region)", range(len(location_options)), format_func=lambda i: location_options[i], index=0)
    psh = psh_df.iloc[location_idx]["PSH"]
    location_name = psh_df.iloc[location_idx]["Region"]
    county_name = psh_df.iloc[location_idx]["County"]

    st.markdown("---")

    col1, col2 = st.columns(2)
    with col1:
        sys_voltage = st.selectbox("System Voltage", [12, 24, 48], index=2)
        panel_wp = st.selectbox("Panel Wattage (Wp)", [200, 250, 330, 400, 450, 540, 550, 580, 600], index=6)
        loss_factor = st.number_input("System Loss Factor", min_value=1.0, max_value=1.5, value=1.2, step=0.05)
    with col2:
        autonomy = st.number_input("Days of Autonomy", min_value=1, max_value=7, value=3)
        batt_type = st.selectbox("Battery Type", ["LiFePO4 (90% DoD)", "Lead-Acid (50% DoD)"], index=0)
        inv_eff = st.number_input("Inverter Efficiency", min_value=0.80, max_value=0.99, value=0.93, step=0.01)

    batt_eff = st.number_input("Battery Charge Efficiency", min_value=0.80, max_value=0.99, value=0.95, step=0.01)
    temp_derate = st.number_input("Temperature Derating Factor", min_value=0.70, max_value=1.0, value=0.90, step=0.01)

    is_li = "LiFePO4" in batt_type
    dod = 0.90 if is_li else 0.50

    if system_type in ["Grid-Tied", "Hybrid"]:
        st.markdown("---")
        st.markdown("### 💰 Financial Parameters")
        monthly_bill = st.number_input("Monthly KPLC Bill (KES)", min_value=0, value=25000, step=1000)
        avg_tariff = st.number_input("Avg Tariff (KES/kWh)", min_value=5.0, max_value=40.0, value=21.80, step=0.50)
        solar_offset = st.slider("Solar Offset Target (%)", 10, 100, 80)
        cost_per_wp = st.number_input("Installed Cost per Wp (KES)", min_value=50, max_value=200, value=95)
        net_meter_rate = st.number_input("Net Metering Rate (KES/kWh)", min_value=0.0, max_value=30.0, value=10.0, step=0.5)
        tariff_escalation = st.number_input("Annual Tariff Escalation (%)", min_value=0.0, max_value=15.0, value=5.0, step=0.5)
        discount_rate = st.number_input("Discount Rate (%)", min_value=1.0, max_value=25.0, value=12.0, step=0.5)

    if system_type == "Hybrid":
        st.markdown("---")
        st.markdown("### ⚡ Hybrid & Peak Shaving")
        solar_coverage = st.slider("Solar Coverage (%)", 10, 100, 70)
        batt_backup_hrs = st.number_input("Battery Backup Hours", min_value=1, max_value=24, value=6)
        peak_demand_kva = st.number_input("Current Peak Demand (kVA)", min_value=10, max_value=2000, value=200)
        demand_charge = st.number_input("Demand Charge (KES/kVA/mo)", min_value=100, max_value=1000, value=520)
        target_peak_kva = st.number_input("Target Peak After Shaving (kVA)", min_value=10, max_value=2000, value=150)


# ═══════════════════════════════════════════════════════════════════
# MAIN TABS
# ═══════════════════════════════════════════════════════════════════
tab_load, tab_sizing, tab_finance, tab_bom, tab_epra, tab_library = st.tabs([
    "⚡ Load Calculator",
    "🔧 System Sizing",
    "💰 Financial Analysis",
    "📋 Bill of Materials",
    "🛡️ EPRA Compliance",
    "📚 Appliance Library"
])


# ═══════════════════════════════════════════════════════════════════
# TAB 1: LOAD CALCULATOR
# ═══════════════════════════════════════════════════════════════════
with tab_load:
    st.markdown('<div class="section-header">⚡ LOAD ANALYSIS — Select Appliances from Library</div>', unsafe_allow_html=True)

    lib_df = get_appliance_library()
    categories = ["All"] + sorted(lib_df["Category"].unique().tolist())

    col_a, col_b = st.columns([2, 1])
    with col_a:
        sel_cat = st.selectbox("Filter by Category", categories, key="load_cat_filter")
    with col_b:
        search = st.text_input("Search", placeholder="e.g. fridge, pump...", key="load_search")

    filtered = lib_df.copy()
    if sel_cat != "All":
        filtered = filtered[filtered["Category"] == sel_cat]
    if search:
        filtered = filtered[filtered["Appliance"].str.contains(search, case=False, na=False)]

    # Appliance selector
    app_options = filtered["Appliance"].tolist()
    if app_options:
        col1, col2, col3 = st.columns([3, 1, 1])
        with col1:
            selected_app = st.selectbox("Select Appliance", app_options, key="app_selector")
        with col2:
            qty = st.number_input("Qty", min_value=1, max_value=500, value=1, key="app_qty")
        with col3:
            st.markdown("<br>", unsafe_allow_html=True)
            if st.button("➕ Add", use_container_width=True, type="primary"):
                app_data = lib_df[lib_df["Appliance"] == selected_app].iloc[0]
                existing = st.session_state.loads
                if selected_app in existing["Appliance"].values:
                    existing.loc[existing["Appliance"] == selected_app, "Qty"] += qty
                else:
                    new_row = pd.DataFrame([{
                        "Appliance": selected_app,
                        "Category": app_data["Category"],
                        "Qty": qty,
                        "Wattage_W": app_data["Wattage_W"],
                        "Surge_Factor": app_data["Surge_Factor"],
                        "Hours_per_Day": app_data["Hours_per_Day"]
                    }])
                    st.session_state.loads = pd.concat([existing, new_row], ignore_index=True)
                st.rerun()

    # Display current loads
    loads = st.session_state.loads
    if len(loads) > 0:
        st.markdown("---")

        # Compute derived columns
        display_df = loads.copy()
        display_df["Surge_W"] = display_df["Qty"] * display_df["Wattage_W"] * display_df["Surge_Factor"]
        display_df["Daily_Wh"] = display_df["Qty"] * display_df["Wattage_W"] * display_df["Hours_per_Day"]
        display_df["Total_W"] = display_df["Qty"] * display_df["Wattage_W"]

        # Editable table
        edited = st.data_editor(
            display_df[["Appliance", "Category", "Qty", "Wattage_W", "Surge_Factor", "Hours_per_Day", "Total_W", "Surge_W", "Daily_Wh"]],
            column_config={
                "Appliance": st.column_config.TextColumn("Appliance", width="large"),
                "Category": st.column_config.TextColumn("Category", width="medium"),
                "Qty": st.column_config.NumberColumn("Qty", min_value=0, max_value=500, step=1),
                "Wattage_W": st.column_config.NumberColumn("Watts (W)", format="%d"),
                "Surge_Factor": st.column_config.NumberColumn("Surge ×", format="%.1f"),
                "Hours_per_Day": st.column_config.NumberColumn("Hrs/Day", format="%.1f"),
                "Total_W": st.column_config.NumberColumn("Load (W)", format="%d", disabled=True),
                "Surge_W": st.column_config.NumberColumn("Surge (W)", format="%d", disabled=True),
                "Daily_Wh": st.column_config.NumberColumn("Wh/Day", format="%d", disabled=True),
            },
            hide_index=True,
            use_container_width=True,
            num_rows="dynamic",
            key="load_editor"
        )

        # Update state from editor
        if edited is not None:
            st.session_state.loads = edited[["Appliance", "Category", "Qty", "Wattage_W", "Surge_Factor", "Hours_per_Day"]].copy()

        if st.button("🗑️ Clear All Loads", type="secondary"):
            st.session_state.loads = pd.DataFrame(columns=["Appliance", "Category", "Qty", "Wattage_W", "Surge_Factor", "Hours_per_Day"])
            st.rerun()

        # LOAD SUMMARY
        total_continuous = (loads["Qty"] * loads["Wattage_W"]).sum()
        total_surge = (loads["Qty"] * loads["Wattage_W"] * loads["Surge_Factor"]).sum()
        max_single_surge = (loads["Qty"] * loads["Wattage_W"] * loads["Surge_Factor"]).max() if len(loads) > 0 else 0
        daily_wh_raw = (loads["Qty"] * loads["Wattage_W"] * loads["Hours_per_Day"]).sum()
        daily_wh = daily_wh_raw * loss_factor
        daily_kwh = daily_wh / 1000
        monthly_kwh = daily_kwh * 30
        monthly_bill_est = monthly_kwh * 21.8

        st.markdown("---")
        st.markdown('<div class="section-header">📊 LOAD SUMMARY</div>', unsafe_allow_html=True)

        c1, c2, c3, c4 = st.columns(4)
        with c1:
            st.markdown(f'<div class="metric-card gold"><div class="metric-value">{fmt(daily_kwh, 1)}</div><div class="metric-label">kWh/Day (with losses)</div></div>', unsafe_allow_html=True)
        with c2:
            st.markdown(f'<div class="metric-card"><div class="metric-value blue">{fmt(total_continuous)}</div><div class="metric-label">Continuous Load (W)</div></div>', unsafe_allow_html=True)
        with c3:
            st.markdown(f'<div class="metric-card"><div class="metric-value red">{fmt(total_surge)}</div><div class="metric-label">Total Surge (W)</div></div>', unsafe_allow_html=True)
        with c4:
            st.markdown(f'<div class="metric-card"><div class="metric-value green">{fmt(monthly_bill_est)}</div><div class="metric-label">Est. Bill (KES/mo)</div></div>', unsafe_allow_html=True)

        # Energy breakdown chart
        if len(loads) > 0:
            chart_df = loads.copy()
            chart_df["Daily_Wh"] = chart_df["Qty"] * chart_df["Wattage_W"] * chart_df["Hours_per_Day"]
            cat_energy = chart_df.groupby("Category")["Daily_Wh"].sum().reset_index()

            fig = px.pie(cat_energy, values="Daily_Wh", names="Category",
                        color_discrete_sequence=px.colors.sequential.Sunset,
                        hole=0.45)
            fig.update_layout(
                plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)",
                font=dict(color="#E8ECF1", family="DM Sans"),
                legend=dict(font=dict(size=11)),
                margin=dict(t=20, b=20, l=20, r=20),
                height=300
            )
            st.plotly_chart(fig, use_container_width=True)
    else:
        st.info("👆 Select appliances from the dropdown above and click **Add** to build your load profile.")
        daily_wh = 0
        daily_kwh = 0
        daily_wh_raw = 0
        total_continuous = 0
        total_surge = 0
        max_single_surge = 0
        monthly_kwh = 0
        monthly_bill_est = 0


# ═══════════════════════════════════════════════════════════════════
# SIZING CALCULATIONS (shared)
# ═══════════════════════════════════════════════════════════════════
# Battery
cycle_life = 5000 if is_li else 1200
unit_cost = 85000 if is_li else 45000
required_wh = (daily_wh * autonomy) / (inv_eff * batt_eff) if (inv_eff * batt_eff) > 0 else 0
batt_ah = required_wh / (sys_voltage * dod) if (sys_voltage * dod) > 0 else 0
batt_series = 1 if is_li else (1 if sys_voltage == 12 else (2 if sys_voltage == 24 else 4))
batt_parallel = max(1, int(np.ceil(batt_ah / 200))) if batt_ah > 0 else 0
total_batt_units = batt_series * batt_parallel
batt_cost = total_batt_units * unit_cost
batt_kwh = batt_ah * sys_voltage / 1000

# Solar Array
cable_loss = 0.03
design_output = daily_wh / (inv_eff * batt_eff * (1 - cable_loss)) if (inv_eff * batt_eff * (1 - cable_loss)) > 0 else 0
array_wp = design_output / (psh * temp_derate) if (psh * temp_derate) > 0 else 0
num_panels = max(1, int(np.ceil(array_wp / panel_wp))) if array_wp > 0 else 0
panels_per_string = max(1, int(np.ceil(sys_voltage / 36)))
num_strings = max(1, int(np.ceil(num_panels / panels_per_string))) if num_panels > 0 else 0
actual_array_wp = num_panels * panel_wp
panel_cost_unit = 22000 if panel_wp >= 500 else (18000 if panel_wp >= 400 else 15000)
panel_cost = num_panels * panel_cost_unit

# Inverter
inv_continuous = total_continuous * 1.25
inv_surge = total_surge
inv_rating_w = max(inv_continuous, inv_surge)
inv_kva = max(1, int(np.ceil(inv_rating_w / 1000 / 0.8))) if inv_rating_w > 0 else 0
inv_cost = inv_kva * 30000

# MPPT
mppt_current = max(1, int(np.ceil(actual_array_wp / (sys_voltage * 0.95)))) if actual_array_wp > 0 else 0

# Total system cost
install_cost = int((panel_cost + batt_cost + inv_cost) * 0.15)
total_system_cost = panel_cost + batt_cost + inv_cost + install_cost + 50000


# ═══════════════════════════════════════════════════════════════════
# TAB 2: SYSTEM SIZING
# ═══════════════════════════════════════════════════════════════════
with tab_sizing:
    if daily_wh == 0:
        st.warning("⚠️ Add appliances in the **Load Calculator** tab first to generate sizing results.")
    else:
        st.markdown('<div class="section-header">🔧 SYSTEM SIZING RESULTS</div>', unsafe_allow_html=True)

        # Hero metrics
        c1, c2, c3, c4 = st.columns(4)
        with c1:
            st.markdown(f'<div class="metric-card gold"><div class="metric-value">{fmt(actual_array_wp/1000, 1)}</div><div class="metric-label">kWp Array</div></div>', unsafe_allow_html=True)
        with c2:
            st.markdown(f'<div class="metric-card"><div class="metric-value blue">{fmt(batt_kwh, 1)}</div><div class="metric-label">kWh Battery</div></div>', unsafe_allow_html=True)
        with c3:
            st.markdown(f'<div class="metric-card"><div class="metric-value green">{num_panels}</div><div class="metric-label">Panels ({panel_wp}Wp)</div></div>', unsafe_allow_html=True)
        with c4:
            st.markdown(f'<div class="metric-card"><div class="metric-value">{inv_kva}</div><div class="metric-label">kVA Inverter</div></div>', unsafe_allow_html=True)

        # Detailed sections
        col_left, col_right = st.columns(2)

        with col_left:
            st.markdown('<div class="section-header">☀️ SOLAR ARRAY</div>', unsafe_allow_html=True)
            st.markdown(f"""<div class="result-card">
                <div class="result-row"><span class="result-label">Design Output Required</span><span class="result-value">{fmt(design_output)} Wh/day</span></div>
                <div class="result-row"><span class="result-label">Required Array Size</span><span class="result-value gold">{fmt(array_wp)} Wp</span></div>
                <div class="result-row"><span class="result-label">Number of Panels</span><span class="result-value">{num_panels} × {panel_wp}Wp</span></div>
                <div class="result-row"><span class="result-label">String Configuration</span><span class="result-value">{num_strings} strings × {panels_per_string} panels</span></div>
                <div class="result-row"><span class="result-label">Actual Array Size</span><span class="result-value green">{fmt(actual_array_wp)} Wp</span></div>
                <div class="result-row"><span class="result-label">Panel Cost</span><span class="result-value">{fmt_kes(panel_cost)}</span></div>
            </div>""", unsafe_allow_html=True)

            st.markdown('<div class="section-header">⚡ INVERTER & MPPT</div>', unsafe_allow_html=True)
            st.markdown(f"""<div class="result-card">
                <div class="result-row"><span class="result-label">Continuous × 1.25</span><span class="result-value">{fmt(inv_continuous)} W</span></div>
                <div class="result-row"><span class="result-label">Max Surge Load</span><span class="result-value red">{fmt(total_surge)} W</span></div>
                <div class="result-row"><span class="result-label">Inverter Rating</span><span class="result-value gold">{inv_kva} kVA ({sys_voltage}V)</span></div>
                <div class="result-row"><span class="result-label">MPPT Charge Current</span><span class="result-value">{mppt_current} A</span></div>
            </div>""", unsafe_allow_html=True)

        with col_right:
            st.markdown(f'<div class="section-header">🔋 BATTERY BANK ({"LiFePO4" if is_li else "Lead-Acid"})</div>', unsafe_allow_html=True)
            st.markdown(f"""<div class="result-card">
                <div class="result-row"><span class="result-label">Depth of Discharge</span><span class="result-value">{int(dod*100)}%</span></div>
                <div class="result-row"><span class="result-label">Required Energy</span><span class="result-value">{fmt(required_wh)} Wh</span></div>
                <div class="result-row"><span class="result-label">Required Capacity</span><span class="result-value gold">{fmt(batt_ah)} Ah</span></div>
                <div class="result-row"><span class="result-label">Bank Config</span><span class="result-value">{batt_series}S × {batt_parallel}P (200Ah)</span></div>
                <div class="result-row"><span class="result-label">Total Battery Units</span><span class="result-value">{total_batt_units}</span></div>
                <div class="result-row"><span class="result-label">Total Storage</span><span class="result-value blue">{fmt(batt_kwh, 1)} kWh</span></div>
                <div class="result-row"><span class="result-label">Cycle Life</span><span class="result-value">{fmt(cycle_life)} cycles</span></div>
                <div class="result-row"><span class="result-label">Battery Cost</span><span class="result-value">{fmt_kes(batt_cost)}</span></div>
            </div>""", unsafe_allow_html=True)

            # Comparison chart
            st.markdown('<div class="section-header">📊 COST BREAKDOWN</div>', unsafe_allow_html=True)
            fig_cost = go.Figure(go.Bar(
                x=[panel_cost, batt_cost, inv_cost, install_cost, 50000],
                y=["Panels", "Batteries", "Inverter", "Installation", "Accessories"],
                orientation="h",
                marker_color=["#F5A623", "#3498DB", "#27AE60", "#8E44AD", "#E74C3C"],
                text=[fmt_kes(v) for v in [panel_cost, batt_cost, inv_cost, install_cost, 50000]],
                textposition="auto",
                textfont=dict(size=11)
            ))
            fig_cost.update_layout(
                plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)",
                font=dict(color="#E8ECF1", family="DM Sans", size=12),
                margin=dict(t=10, b=10, l=10, r=10), height=220,
                xaxis=dict(showgrid=False, showticklabels=False),
                yaxis=dict(showgrid=False)
            )
            st.plotly_chart(fig_cost, use_container_width=True)

        # Hybrid section
        if system_type == "Hybrid" and daily_wh > 0:
            st.markdown("---")
            st.markdown('<div class="section-header">🔀 HYBRID ENERGY ALLOCATION — Solar → Battery → Grid</div>', unsafe_allow_html=True)
            solar_wh = daily_wh * (solar_coverage / 100)
            batt_wh_h = total_continuous * batt_backup_hrs
            grid_wh = max(0, daily_wh - solar_wh - batt_wh_h)

            c1, c2, c3 = st.columns(3)
            with c1:
                st.markdown(f'<div class="metric-card"><div class="metric-value">{fmt(solar_wh)}</div><div class="metric-label">Solar (Wh)</div></div>', unsafe_allow_html=True)
            with c2:
                st.markdown(f'<div class="metric-card"><div class="metric-value blue">{fmt(batt_wh_h)}</div><div class="metric-label">Battery (Wh)</div></div>', unsafe_allow_html=True)
            with c3:
                st.markdown(f'<div class="metric-card"><div class="metric-value red">{fmt(grid_wh)}</div><div class="metric-label">Grid (Wh)</div></div>', unsafe_allow_html=True)

            # Peak Shaving
            st.markdown('<div class="section-header">📉 PEAK SHAVING CALCULATOR</div>', unsafe_allow_html=True)
            shaving_kva = peak_demand_kva - target_peak_kva
            current_demand_cost = peak_demand_kva * demand_charge
            new_demand_cost = target_peak_kva * demand_charge
            monthly_savings_ps = current_demand_cost - new_demand_cost
            annual_savings_ps = monthly_savings_ps * 12
            shaving_batt_cost = max(1, int(np.ceil(shaving_kva * 0.8 * 2 * 1000 / sys_voltage / 200))) * 85000
            ps_payback = shaving_batt_cost / annual_savings_ps if annual_savings_ps > 0 else 0

            c1, c2, c3 = st.columns(3)
            with c1:
                st.markdown(f'<div class="metric-card"><div class="metric-value green">{fmt_kes(annual_savings_ps)}</div><div class="metric-label">Annual Demand Savings</div></div>', unsafe_allow_html=True)
            with c2:
                st.markdown(f'<div class="metric-card"><div class="metric-value">{fmt(ps_payback, 1)} yrs</div><div class="metric-label">Payback Period</div></div>', unsafe_allow_html=True)
            with c3:
                st.markdown(f'<div class="metric-card"><div class="metric-value blue">{shaving_kva} kVA</div><div class="metric-label">Peak Shaved</div></div>', unsafe_allow_html=True)


# ═══════════════════════════════════════════════════════════════════
# TAB 3: FINANCIAL ANALYSIS
# ═══════════════════════════════════════════════════════════════════
with tab_finance:
    if system_type in ["Grid-Tied", "Hybrid"] and daily_wh > 0:
        st.markdown('<div class="section-header">💰 ROI & PAYBACK ANALYSIS</div>', unsafe_allow_html=True)

        monthly_consumption = monthly_bill / avg_tariff if avg_tariff > 0 else 0
        monthly_solar_target = monthly_consumption * (solar_offset / 100)
        daily_solar_target = monthly_solar_target / 30
        sys_losses = 0.80
        required_kwp = daily_solar_target / (psh * sys_losses) if (psh * sys_losses) > 0 else 0
        gt_panels = max(1, int(np.ceil(required_kwp * 1000 / panel_wp)))
        actual_kwp = gt_panels * panel_wp / 1000
        gt_total_cost = actual_kwp * 1000 * cost_per_wp
        annual_production = actual_kwp * psh * sys_losses * 365
        annual_savings = annual_production * avg_tariff
        export_pct = 0.10
        annual_export = annual_production * export_pct * net_meter_rate
        total_annual_benefit = annual_savings + annual_export
        payback = gt_total_cost / total_annual_benefit if total_annual_benefit > 0 else 0

        # 25-year cash flow
        cashflows = [-gt_total_cost]
        cumulative = [-gt_total_cost]
        current_tariff = avg_tariff
        oam = gt_total_cost * 0.01
        for y in range(1, 26):
            current_tariff *= (1 + tariff_escalation / 100)
            savings = annual_production * current_tariff
            export_rev = annual_production * export_pct * net_meter_rate
            maintenance = oam * (1.03 ** y)
            net = savings + export_rev - maintenance
            cashflows.append(net)
            cumulative.append(cumulative[-1] + net)

        npv = cashflows[0] + sum(cf / (1 + discount_rate/100)**y for y, cf in enumerate(cashflows[1:], 1))
        irr = compute_irr(cashflows) * 100
        roi = ((cumulative[25] - cashflows[0]) / -cashflows[0]) * 100 if cashflows[0] != 0 else 0

        # Hero metrics
        c1, c2, c3, c4 = st.columns(4)
        with c1:
            st.markdown(f'<div class="metric-card gold"><div class="metric-value green">{fmt(payback, 1)}</div><div class="metric-label">Payback (Years)</div></div>', unsafe_allow_html=True)
        with c2:
            st.markdown(f'<div class="metric-card"><div class="metric-value blue">{fmt(irr, 1)}%</div><div class="metric-label">IRR</div></div>', unsafe_allow_html=True)
        with c3:
            st.markdown(f'<div class="metric-card"><div class="metric-value">{fmt(roi, 0)}%</div><div class="metric-label">25-Year ROI</div></div>', unsafe_allow_html=True)
        with c4:
            st.markdown(f'<div class="metric-card"><div class="metric-value green">{fmt_kes(npv)}</div><div class="metric-label">NPV</div></div>', unsafe_allow_html=True)

        col_l, col_r = st.columns(2)
        with col_l:
            st.markdown(f"""<div class="result-card">
                <div class="section-header">📋 Investment Summary</div>
                <div class="result-row"><span class="result-label">System Size</span><span class="result-value">{fmt(actual_kwp, 2)} kWp ({gt_panels} panels)</span></div>
                <div class="result-row"><span class="result-label">Total Investment</span><span class="result-value red">{fmt_kes(gt_total_cost)}</span></div>
                <div class="result-row"><span class="result-label">Annual Production</span><span class="result-value">{fmt(annual_production)} kWh</span></div>
                <div class="result-row"><span class="result-label">Annual Savings</span><span class="result-value green">{fmt_kes(annual_savings)}</span></div>
                <div class="result-row"><span class="result-label">Net Meter Revenue</span><span class="result-value">{fmt_kes(annual_export)}/yr</span></div>
                <div class="result-row"><span class="result-label">Total Annual Benefit</span><span class="result-value gold">{fmt_kes(total_annual_benefit)}</span></div>
            </div>""", unsafe_allow_html=True)

        with col_r:
            # Cumulative cash flow chart
            fig_cf = go.Figure()
            colors = ["#E74C3C" if v < 0 else "#27AE60" for v in cumulative]
            fig_cf.add_trace(go.Bar(x=list(range(26)), y=cumulative, marker_color=colors, name="Cumulative"))
            fig_cf.add_hline(y=0, line_dash="dash", line_color="#F5A623", line_width=1)
            fig_cf.update_layout(
                title="25-Year Cumulative Cash Flow (KES)",
                plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)",
                font=dict(color="#E8ECF1", family="DM Sans", size=11),
                margin=dict(t=40, b=30, l=10, r=10), height=350,
                xaxis=dict(title="Year", showgrid=False, dtick=5),
                yaxis=dict(showgrid=True, gridcolor="#1E3050"),
                showlegend=False
            )
            st.plotly_chart(fig_cf, use_container_width=True)

        # Cash flow table
        with st.expander("📊 Detailed 25-Year Cash Flow Table"):
            cf_df = pd.DataFrame({
                "Year": list(range(26)),
                "Net Cash Flow (KES)": [int(c) for c in cashflows],
                "Cumulative (KES)": [int(c) for c in cumulative]
            })
            st.dataframe(cf_df, use_container_width=True, hide_index=True)

    elif system_type == "Off-Grid" and daily_wh > 0:
        st.markdown('<div class="section-header">💰 OFF-GRID COST ANALYSIS</div>', unsafe_allow_html=True)

        c1, c2, c3 = st.columns(3)
        with c1:
            st.markdown(f'<div class="metric-card gold"><div class="metric-value">{fmt_kes(total_system_cost)}</div><div class="metric-label">Total System Cost</div></div>', unsafe_allow_html=True)
        with c2:
            payback_months = total_system_cost / monthly_bill_est if monthly_bill_est > 0 else 0
            st.markdown(f'<div class="metric-card"><div class="metric-value green">{fmt(payback_months / 12, 1)} yrs</div><div class="metric-label">Payback vs KPLC Bill</div></div>', unsafe_allow_html=True)
        with c3:
            cost_per_kwh = total_system_cost / (daily_kwh * 365 * 15) if daily_kwh > 0 else 0
            st.markdown(f'<div class="metric-card"><div class="metric-value blue">{fmt(cost_per_kwh, 1)}</div><div class="metric-label">LCOE (KES/kWh, 15yr)</div></div>', unsafe_allow_html=True)

        st.markdown(f"""<div class="result-card">
            <div class="result-row"><span class="result-label">Panel Cost</span><span class="result-value">{fmt_kes(panel_cost)}</span></div>
            <div class="result-row"><span class="result-label">Battery Cost</span><span class="result-value">{fmt_kes(batt_cost)}</span></div>
            <div class="result-row"><span class="result-label">Inverter Cost</span><span class="result-value">{fmt_kes(inv_cost)}</span></div>
            <div class="result-row"><span class="result-label">Installation</span><span class="result-value">{fmt_kes(install_cost)}</span></div>
            <div class="result-row"><span class="result-label">Accessories & Cabling</span><span class="result-value">KES 50,000</span></div>
            <div class="result-row"><span class="result-label">Monthly KPLC Savings</span><span class="result-value green">{fmt_kes(monthly_bill_est)}/mo</span></div>
        </div>""", unsafe_allow_html=True)
    else:
        st.info("Add appliances in the **Load Calculator** tab and select **Grid-Tied** or **Hybrid** in the sidebar for full financial analysis.")


# ═══════════════════════════════════════════════════════════════════
# TAB 4: BILL OF MATERIALS
# ═══════════════════════════════════════════════════════════════════
with tab_bom:
    if daily_wh == 0:
        st.warning("⚠️ Add appliances first to generate the Bill of Materials.")
    else:
        st.markdown('<div class="section-header">📋 BILL OF MATERIALS — Auto-Generated</div>', unsafe_allow_html=True)

        bom_items = [
            ("Solar Panels", f"PV Module {panel_wp}Wp Mono PERC/TOPCon", num_panels, "pcs", panel_cost_unit, panel_cost),
            ("Solar Panels", "Panel Mounting Structure (Galvanized Steel)", num_panels, "sets", 3500, num_panels * 3500),
            ("Solar Panels", "MC4 Connectors (pair, IP67)", num_panels * 2, "pairs", 150, num_panels * 2 * 150),
            ("Energy Storage", f"{'LiFePO4 48V' if is_li else 'Lead-Acid 12V'} 200Ah Battery", total_batt_units, "pcs", unit_cost, batt_cost),
            ("Energy Storage", "Battery Rack / Cabinet (Steel, Ventilated)", max(1, int(np.ceil(total_batt_units / 8))), "sets", 15000, max(1, int(np.ceil(total_batt_units / 8))) * 15000),
            ("Power Electronics", f"Hybrid Inverter/Charger {inv_kva}kVA {sys_voltage}V", 1, "pcs", inv_cost, inv_cost),
            ("Power Electronics", f"MPPT Charge Controller {mppt_current}A", max(1, int(np.ceil(actual_array_wp / max(1, inv_kva * 1000)))), "pcs", 45000, max(1, int(np.ceil(actual_array_wp / max(1, inv_kva * 1000)))) * 45000),
            ("Protection", "DC Isolator (Array Side, 600V 32A)", num_strings, "pcs", 2500, num_strings * 2500),
            ("Protection", "DC Isolator (Battery Side, 200V 100A)", 1, "pcs", 3500, 3500),
            ("Protection", "AC Distribution Board (8-Way + MCBs)", 1, "pcs", 8000, 8000),
            ("Protection", "AC Surge Protector (SPD Type 2, 275V 40kA)", 1, "pcs", 4500, 4500),
            ("Protection", "DC Surge Protector (SPD, 1000V DC)", 1, "pcs", 5500, 5500),
            ("Protection", "Earth Leakage RCCB (40A 30mA)", 1, "pcs", 3000, 3000),
            ("Cabling", "DC Cable Solar-MPPT (6mm² XLPE Double Insulated)", num_strings * 30, "m", 180, num_strings * 30 * 180),
            ("Cabling", "DC Cable Battery (25mm² Flexible Copper)", 20, "m", 550, 11000),
            ("Cabling", "AC Cable Inverter-DB (10mm² PVC Copper)", 15, "m", 350, 5250),
            ("Cabling", "Earth Cable (16mm² Green/Yellow Copper)", 30, "m", 280, 8400),
            ("Accessories", "Earth Rod (1.5m Copper Bonded, 5/8\")", 2, "pcs", 1800, 3600),
            ("Accessories", "Lightning Arrestor (Type 1+2)", 1, "pcs", 12000, 12000),
            ("Accessories", "Energy Meter (Bi-directional)", 1, "pcs", 15000, 15000),
            ("Accessories", "Combiner Box (4-in 1-out w/ fuses)", max(1, num_strings), "pcs", 6000, max(1, num_strings) * 6000),
            ("Installation", "Installation Labour (Certified Installer)", 1, "lot", install_cost, install_cost),
            ("Installation", "Transport & Logistics", 1, "lot", 25000, 25000),
            ("Compliance", "EPRA License Application Fee", 1, "lot", 5000, 5000),
            ("Compliance", "Inspection, Testing & Commissioning", 1, "lot", 15000, 15000),
        ]

        bom_df = pd.DataFrame(bom_items, columns=["Category", "Description", "Qty", "Unit", "Unit Cost (KES)", "Total (KES)"])

        st.dataframe(
            bom_df,
            column_config={
                "Unit Cost (KES)": st.column_config.NumberColumn(format="KES %d"),
                "Total (KES)": st.column_config.NumberColumn(format="KES %d"),
            },
            hide_index=True,
            use_container_width=True
        )

        subtotal = bom_df["Total (KES)"].sum()
        contingency = subtotal * 0.05
        vat = (subtotal + contingency) * 0.16
        grand_total = subtotal + contingency + vat

        st.markdown("---")
        c1, c2, c3, c4 = st.columns(4)
        with c1:
            st.markdown(f'<div class="metric-card"><div class="metric-value">{fmt_kes(subtotal)}</div><div class="metric-label">Subtotal</div></div>', unsafe_allow_html=True)
        with c2:
            st.markdown(f'<div class="metric-card"><div class="metric-value blue">{fmt_kes(contingency)}</div><div class="metric-label">Contingency (5%)</div></div>', unsafe_allow_html=True)
        with c3:
            st.markdown(f'<div class="metric-card"><div class="metric-value red">{fmt_kes(vat)}</div><div class="metric-label">VAT (16%)</div></div>', unsafe_allow_html=True)
        with c4:
            st.markdown(f'<div class="metric-card gold"><div class="metric-value">{fmt_kes(grand_total)}</div><div class="metric-label">Grand Total</div></div>', unsafe_allow_html=True)

        # Download BOM as Excel
        buf = BytesIO()
        bom_df.to_excel(buf, index=False, sheet_name="BOM")
        buf.seek(0)
        st.download_button("📥 Download BOM as Excel", buf, "SolarSizeKE_BOM.xlsx", "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")


# ═══════════════════════════════════════════════════════════════════
# TAB 5: EPRA COMPLIANCE
# ═══════════════════════════════════════════════════════════════════
with tab_epra:
    st.markdown('<div class="section-header">🛡️ SYSTEM DESIGN DECLARATION — EPRA Solar PV Licensing (Kenya, 2026)</div>', unsafe_allow_html=True)
    st.caption("As required under the Energy (Solar Photovoltaic Systems) Regulations, 2024 — Energy & Petroleum Regulatory Authority")

    # Project Info
    st.markdown("#### Section A: Project Information")
    col1, col2 = st.columns(2)
    with col1:
        epra_project = st.text_input("Project Name", value=st.session_state.project_name, key="epra_proj")
        epra_address = st.text_input("Project Address")
        epra_gps = st.text_input("GPS Coordinates")
        epra_installer = st.text_input("Installer Company")
        epra_engineer = st.text_input("Lead Engineer")
    with col2:
        epra_client = st.text_input("Client Name", value=st.session_state.client_name, key="epra_client")
        epra_county = st.text_input("County", value=county_name)
        epra_sysdetail = st.selectbox("System Type (EPRA)", ["Off-Grid", "Grid-Tied", "Hybrid"])
        epra_license = st.text_input("EPRA License No.")
        epra_date = st.date_input("Design Date")

    # System Specs — auto-populated
    st.markdown("---")
    st.markdown("#### Section B: System Specifications (Auto-Populated)")

    specs = {
        "Total PV Array Capacity": f"{fmt(actual_array_wp / 1000, 2)} kWp",
        "Module Wattage": f"{panel_wp} Wp",
        "Number of Modules": str(num_panels),
        "Array Configuration": f"{num_strings} strings × {panels_per_string} modules/string",
        "Inverter Rating": f"{inv_kva} kVA",
        "Battery Type": "LiFePO4" if is_li else "Lead-Acid GEL/AGM",
        "Battery Capacity": f"{fmt(batt_ah)} Ah / {fmt(batt_kwh, 1)} kWh",
        "System Voltage": f"{sys_voltage}V DC",
        "MPPT Controller": f"{mppt_current}A",
        "Location": f"{location_name}, {county_name}",
        "Peak Sun Hours": f"{psh} kWh/m²/day",
    }

    spec_html = '<div class="result-card">'
    for k, v in specs.items():
        spec_html += f'<div class="result-row"><span class="result-label">{k}</span><span class="result-value">{v}</span></div>'
    spec_html += '</div>'
    st.markdown(spec_html, unsafe_allow_html=True)

    # Protection Checklist
    st.markdown("---")
    st.markdown("#### Section C: Protection & Safety Devices")
    protection_items = [
        "DC Isolator (Array Side) — Rated ≥ 1.25 × Isc",
        "DC Isolator (Battery Side) — Rated for battery short-circuit current",
        "AC Isolator (Inverter Output)",
        "AC Surge Protection Device (SPD Type 2)",
        "DC Surge Protection Device",
        "Earth Leakage Circuit Breaker (RCCB) — 30mA sensitivity",
        "Earthing System — Min 2× earth rods, resistance < 5Ω",
        "Lightning Protection — As per BS EN 62305 / KS IEC 62305",
        "Anti-Islanding Protection (Grid-Tied) — Per IEEE 1547 / IEC 62116",
    ]

    check_html = '<div class="result-card">'
    for item in protection_items:
        check_html += f'<div class="checklist-item"><div class="check-icon">✓</div><span>{item}</span></div>'
    check_html += '</div>'
    st.markdown(check_html, unsafe_allow_html=True)

    # Compliance Standards
    st.markdown("---")
    st.markdown("#### Section D: Applicable Standards")
    standards = [
        "Energy Act No. 1 of 2019 (Kenya)",
        "Energy (Solar Photovoltaic Systems) Regulations, 2024",
        "IEC 62446 — Grid-Connected PV Systems: Design & Documentation",
        "IEC 60364 — Low Voltage Electrical Installations",
        "KS IEC 61215 — PV Module Design Qualification",
        "KS IEC 61730 — PV Module Safety",
        "IEEE 1547 — Standard for Interconnection (Grid-Tied)",
        "KEBS Standards applicable to solar equipment",
    ]
    for s in standards:
        st.markdown(f"- {s}")

    # Declaration
    st.markdown("---")
    st.markdown("#### Section E: Designer's Declaration")
    st.markdown("""
    > *I hereby declare that this solar PV system has been designed in accordance with all applicable Kenyan energy regulations,
    > IEC standards, and KEBS requirements. The system design meets all safety, performance, and regulatory requirements
    > for installation in Kenya.*
    """)

    col1, col2 = st.columns(2)
    with col1:
        st.text_input("Designer Name", key="dec_name")
        st.text_input("EPRA License No.", key="dec_license")
    with col2:
        st.text_input("Company", key="dec_company")
        st.date_input("Date", key="dec_date")


# ═══════════════════════════════════════════════════════════════════
# TAB 6: APPLIANCE LIBRARY REFERENCE
# ═══════════════════════════════════════════════════════════════════
with tab_library:
    st.markdown('<div class="section-header">📚 KENYA-SPEC APPLIANCE LIBRARY — 64 Residential & C&I Appliances</div>', unsafe_allow_html=True)

    lib_df = get_appliance_library()
    lib_df["Surge_W"] = lib_df["Wattage_W"] * lib_df["Surge_Factor"]
    lib_df["Daily_Wh"] = lib_df["Wattage_W"] * lib_df["Hours_per_Day"]

    cat_filter = st.selectbox("Filter by Category", ["All"] + sorted(lib_df["Category"].unique().tolist()), key="lib_filter")
    if cat_filter != "All":
        lib_df = lib_df[lib_df["Category"] == cat_filter]

    st.dataframe(
        lib_df,
        column_config={
            "Wattage_W": st.column_config.NumberColumn("Watts (W)", format="%d"),
            "Surge_Factor": st.column_config.NumberColumn("Surge ×", format="%.1f"),
            "Surge_W": st.column_config.NumberColumn("Surge (W)", format="%d"),
            "Hours_per_Day": st.column_config.NumberColumn("Hrs/Day", format="%.1f"),
            "Daily_Wh": st.column_config.NumberColumn("Wh/Day", format="%d"),
        },
        hide_index=True,
        use_container_width=True
    )

    # PSH Data
    st.markdown("---")
    st.markdown('<div class="section-header">🗺️ KENYA PEAK SUN HOURS BY REGION</div>', unsafe_allow_html=True)
    psh_df = get_psh_data()

    fig_psh = px.bar(psh_df.sort_values("PSH", ascending=True), x="PSH", y="Region",
                     orientation="h", color="PSH",
                     color_continuous_scale="YlOrRd",
                     text="PSH")
    fig_psh.update_layout(
        plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)",
        font=dict(color="#E8ECF1", family="DM Sans", size=11),
        margin=dict(t=10, b=10, l=10, r=10), height=500,
        xaxis=dict(showgrid=True, gridcolor="#1E3050", title="Peak Sun Hours (kWh/m²/day)"),
        yaxis=dict(showgrid=False),
        coloraxis_showscale=False
    )
    fig_psh.update_traces(textposition="outside", textfont_size=10)
    st.plotly_chart(fig_psh, use_container_width=True)

    # Tariff Table
    st.markdown("---")
    st.markdown('<div class="section-header">⚡ KPLC ELECTRICITY TARIFFS (2025/2026)</div>', unsafe_allow_html=True)
    tariff_df = pd.DataFrame(TARIFF_DATA, columns=["Code", "Category", "Energy (KES/kWh)", "Demand (KES/kVA)", "Fuel Levy (KES/kWh)"])
    st.dataframe(tariff_df, hide_index=True, use_container_width=True)


# ═══════════════════════════════════════════════════════════════════
# FOOTER
# ═══════════════════════════════════════════════════════════════════
st.markdown("---")
st.markdown("""
<div style="text-align: center; padding: 10px 0; color: #4A5F80; font-size: 12px;">
    SolarSizeKE v2.0 | Kenya-Spec Solar PV Sizing Engine | EPRA 2026 Compliant<br>
    Formulas: Σ(P×t)×1.2 | Battery Ah = (Wh × Autonomy) / (V × DoD × η) | Inverter = MAX(Continuous×1.25, Surge)<br>
    Built with Streamlit • Data: NASA/PVGIS, ERC Kenya, KS IEC Standards
</div>
""", unsafe_allow_html=True)
