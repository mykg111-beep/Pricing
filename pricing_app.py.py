import streamlit as st
import pandas as pd
from datetime import datetime

# 1. DATABASE: DATE TO SEASON MAPPING (Derived from Sheet 3)
# In a real app, you can load this from your CSV
SEASONS_2026 = {
    "Off Peak": [("2026-02-12", "2026-02-25"), ("2026-07-02", "2026-07-08"), ("2026-10-29", "2026-11-01")],
    "Shoulder": [("2026-04-02", "2026-04-08"), ("2026-04-23", "2026-05-20"), ("2026-05-28", "2026-06-03"), ("2026-08-27", "2026-10-07")],
    "Peak": [("2026-04-09", "2026-04-22"), ("2026-06-04", "2026-07-01"), ("2026-07-09", "2026-07-22"), ("2026-10-08", "2026-10-28")],
    "Super Peak": [("2025-12-28", "2025-12-30"), ("2026-05-21", "2026-05-27"), ("2026-07-23", "2026-08-26"), ("2026-12-17", "2026-12-31")],
    "Super Off Peak": [("2026-01-01", "2026-02-11"), ("2026-02-26", "2026-04-01"), ("2026-11-02", "2026-12-16")]
}

def get_season(date_obj):
    ds = date_obj.strftime("%Y-%m-%d")
    for season, ranges in SEASONS_2026.items():
        for start, end in ranges:
            if start <= ds <= end:
                return season
    return "Off Peak" # Default

# 2. PRICING MATRICES (Multipliers relative to the Adjusted Base)
# These matrices handle the "Nightly" calculation logic from your dataset
PRICING_DATA = {
    "32": {
        "GlobalBase": 1500,
        "PremiumFactor": 1.3,
        "NightMultipliers": {
            "Standard": {2: 4.3, 3: 4.3, 4: 5.6, 5: 5.8, 6: 6.0, 7: 6.2},
            "Premium": {2: 4.3, 3: 4.36, 4: 5.82, 5: 6.22, 6: 6.52, 7: 7.98}
        }
    },
    "48": {
        "GlobalBase": 1900,
        "PremiumFactor": 1.2,
        "NightMultipliers": {
            "Standard": {2: 4.2, 3: 4.2, 4: 5.4, 5: 5.6, 6: 5.8, 7: 6.0},
            "Premium": {2: 4.2, 3: 4.25, 4: 5.6, 5: 6.0, 6: 6.3, 7: 7.65}
        }
    }
}

SEASON_FACTORS = {
    "Super Off Peak": 0.6,
    "Off Peak": 0.8,
    "Shoulder": 1.0,
    "Peak": 1.2,
    "Super Peak": 1.4
}

# --- APP INTERFACE ---
st.title("2026 Booking Price Calculator")
st.write("Select your stay details below to see the overall price.")

col1, col2, col3 = st.columns(3)

with col1:
    checkin_date = st.date_input("Check-in Date", value=datetime(2026, 7, 3))
with col2:
    size = st.selectbox("Apartment Size", options=["32", "48"])
with col3:
    nights = st.slider("Number of Nights", 2, 7, 7)

# --- CALCULATION LOGIC ---
day_name = checkin_date.strftime("%A")
season = get_season(checkin_date)
is_premium_day = day_name in ["Tuesday", "Wednesday", "Thursday"]

# Logic step 1: Seasonal Base
base = PRICING_DATA[size]["GlobalBase"] * SEASON_FACTORS[season]

# Logic step 2: Apply Premium if mid-week
if is_premium_day:
    base = base * PRICING_DATA[size]["PremiumFactor"]
    multiplier = PRICING_DATA[size]["NightMultipliers"]["Premium"].get(nights, 0)
else:
    multiplier = PRICING_DATA[size]["NightMultipliers"]["Standard"].get(nights, 0)

total_price = base * multiplier

# --- OUTPUT ---
st.divider()
if total_price > 0:
    st.metric(label="Total Price", value=f"£{total_price:,.2f}")
    st.info(f"Booking for {size} people on a {day_name} ({season} season).")
else:
    st.error("Pricing not available for this combination.")