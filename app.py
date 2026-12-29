# ==================================================
# 1. IMPORT LIBRARIES
# ==================================================

from pathlib import Path
from html import escape
import calendar

import pandas as pd
import streamlit as st
import plotly.graph_objects as go


# ==================================================
# 2. PAGE CONFIGURATION
# ==================================================

st.set_page_config(
    page_title="Solar Savings Dashboard",
    page_icon="☀️",
    layout="wide",
    initial_sidebar_state="expanded"
)


# ==================================================
# 3. CUSTOM DASHBOARD STYLING
# ==================================================

st.html("""
<style>

    .block-container {
        padding-top: 3rem;
        padding-bottom: 2rem;
    }

    .dashboard-header {
        background:
            radial-gradient(
                circle at 90% 45%,
                #FBBF24 0%,
                #FBBF24 4%,
                rgba(255,255,255,0.12) 4.2%,
                rgba(255,255,255,0.12) 7%,
                transparent 7.2%
            ),
            linear-gradient(120deg, #0F172A, #134E4A, #0D9488);

        padding: 32px;
        border-radius: 20px;
        margin-bottom: 22px;
    }

    .dashboard-header h1 {
        color: white;
        font-size: 34px;
        font-weight: 750;
        margin: 0;
        padding: 0;
    }

    .dashboard-header p {
        color: #CCFBF1;
        font-size: 16px;
        margin-top: 8px;
        margin-bottom: 0;
    }

    [data-testid="stSidebar"] {
        border-right: 1px solid rgba(128,128,128,0.15);
    }

    [data-testid="stMetricValue"] {
        font-size: 32px;
        font-weight: 700;
    }

    [data-testid="stMetricLabel"] {
        font-size: 16px;
        font-weight: 600;
    }

    .st-key-savings {
        border-top: 5px solid #10B981 !important;
        background: rgba(16,185,129,0.07);
        border-radius: 16px;
    }

    .st-key-generation {
        border-top: 5px solid #F59E0B !important;
        background: rgba(245,158,11,0.07);
        border-radius: 16px;
    }

    .st-key-bestmonth {
        border-top: 5px solid #8B5CF6 !important;
        background: rgba(139,92,246,0.07);
        border-radius: 16px;
    }

    .st-key-independence {
        border-top: 5px solid #3B82F6 !important;
        background: rgba(59,130,246,0.07);
        border-radius: 16px;
    }

    .st-key-savings,
    .st-key-generation,
    .st-key-bestmonth,
    .st-key-independence {
        transition: all 0.3s ease;
    }

    .st-key-savings:hover,
    .st-key-generation:hover,
    .st-key-bestmonth:hover,
    .st-key-independence:hover {
        transform: translateY(-4px);
        box-shadow: 0 8px 20px rgba(0,0,0,0.10);
    }

    .bill-row {
        display: flex;
        justify-content: space-between;
        align-items: center;
        padding: 17px 5px;
        border-bottom: 1px solid rgba(128,128,128,0.20);
        gap: 12px;
        font-size: 16px;
    }

    .bill-amount {
        font-size: 19px;
        font-weight: 700;
        white-space: nowrap;
    }

    .savings-highlight {
        background: rgba(16,185,129,0.12);
        border: 1px solid rgba(16,185,129,0.25);
        padding: 18px;
        border-radius: 12px;
        margin-top: 18px;
        text-align: center;
    }

    .savings-highlight h2 {
        color: #10B981;
        font-size: 30px;
        margin: 0;
        padding: 0;
    }

    .savings-highlight p {
        font-size: 15px;
        margin: 5px 0 0 0;
    }

    .calendar-grid {
        display: grid;
        grid-template-columns: repeat(4, 1fr);
        gap: 10px;
        margin-top: 15px;
        margin-bottom: 15px;
    }

    .month-tile {
        border-radius: 12px;
        padding: 18px 5px;
        text-align: center;
        transition: all 0.2s ease;
        cursor: pointer;
    }

    .month-tile:hover {
        transform: scale(1.05);
        box-shadow: 0px 5px 12px rgba(0,0,0,0.15);
    }

    .month-name {
        font-size: 14px;
        font-weight: 500;
    }

    .month-value {
        font-size: 21px;
        font-weight: 750;
        margin-top: 5px;
    }

    .calendar-legend {
        display: flex;
        align-items: center;
        justify-content: center;
        gap: 18px;
        flex-wrap: wrap;
        font-size: 13px;
        margin-top: 15px;
        margin-bottom: 10px;
    }

    .legend-item {
        display: flex;
        align-items: center;
        gap: 6px;
    }

    .legend-box {
        display: inline-block;
        height: 14px;
        width: 14px;
        border-radius: 4px;
    }

    @media (max-width: 700px) {

        .calendar-grid {
            grid-template-columns: repeat(3, 1fr);
        }

        .dashboard-header h1 {
            font-size: 25px;
        }

        .month-value {
            font-size: 18px;
        }

        .bill-row {
            font-size: 14px;
        }

        .bill-amount {
            font-size: 16px;
        }
    }

</style>
""")


# ==================================================
# 4. LOAD VALIDATED DATASET
# ==================================================

base_path = Path(__file__).resolve().parent

data_path = (
    base_path / "Data" / "MelbourneAirport" /
    "Processed" / "melbourne_airport_weather.csv"
)

if not data_path.exists():
    st.error("Processed weather dataset could not be found.")
    st.stop()

df = pd.read_csv(
    data_path,
    dtype={"station_id": str},
    parse_dates=["date"]
)

df = df.sort_values("date").reset_index(drop=True)

if df.empty:
    st.warning("The dataset is empty.")
    st.stop()


# ==================================================
# 5. SIDEBAR - DASHBOARD FILTERS
# ==================================================

st.sidebar.title("☀️ Solar Analytics")

st.sidebar.caption(
    "Personalise your dashboard using the filters below."
)

st.sidebar.divider()

st.sidebar.subheader("📍 Location & Period")

station_names = {
    "086282": "Melbourne Airport",
    "086068": "Viewbank"
}

selected_station = st.sidebar.selectbox(
    "Weather Station",
    sorted(df["station_id"].unique()),
    format_func=lambda x: station_names.get(x, x),
    help="Choose the location used to estimate solar generation.",
    key="station"
)

station_df = df[df["station_id"] == selected_station]

selected_year = st.sidebar.selectbox(
    "Select Year",
    sorted(station_df["date"].dt.year.unique(), reverse=True),
    key="year"
)

year_df = station_df[
    station_df["date"].dt.year == selected_year
].copy()

selected_period = st.sidebar.selectbox(
    "Select Period",
    [
        "Full Year",
        "January – March",
        "April – June",
        "July – September",
        "October – December",
        "Custom Date Range"
    ],
    help="Compare solar savings across different periods.",
    key="period"
)

period_mapping = {
    "January – March": [1, 2, 3],
    "April – June": [4, 5, 6],
    "July – September": [7, 8, 9],
    "October – December": [10, 11, 12]
}

if selected_period == "Full Year":

    filtered_df = year_df.copy()

elif selected_period == "Custom Date Range":

    date_range = st.sidebar.date_input(
        "Select Date Range",
        value=(
            year_df["date"].min().date(),
            year_df["date"].max().date()
        ),
        min_value=year_df["date"].min().date(),
        max_value=year_df["date"].max().date(),
        format="DD/MM/YYYY",
        key=f"date_range_{selected_station}_{selected_year}"
    )

    if len(date_range) != 2:
        st.info("Please select both start and end dates.")
        st.stop()

    start_date, end_date = date_range

    filtered_df = year_df[
        year_df["date"].dt.date.between(start_date, end_date)
    ].copy()

else:

    filtered_df = year_df[
        year_df["date"].dt.month.isin(
            period_mapping[selected_period]
        )
    ].copy()

if filtered_df.empty:
    st.warning("No records available for the selected period.")
    st.stop()

frequency = st.sidebar.radio(
    "Energy Chart Frequency",
    ["Daily", "Weekly", "Monthly"],
    index=2,
    horizontal=True,
    key="frequency"
)


# ==================================================
# 6. SIDEBAR - HOUSEHOLD SETTINGS
# ==================================================

st.sidebar.divider()

st.sidebar.subheader("🏠 Household Settings")

solar_size = st.sidebar.select_slider(
    "Solar System Size (kW)",
    options=[0.0, 3.0, 5.0, 6.6, 8.0, 10.0, 13.2, 15.0, 20.0],
    value=6.6,
    help="Select the installed capacity of your solar panels.",
    key="solar_size"
)

daily_usage = st.sidebar.slider(
    "Daily Electricity Usage (kWh)",
    min_value=1,
    max_value=100,
    value=20,
    help="Your average daily electricity consumption.",
    key="daily_usage"
)

electricity_rate = st.sidebar.number_input(
    "Electricity Price ($/kWh)",
    min_value=0.0,
    value=0.30,
    step=0.01,
    help="The price you pay for electricity purchased from the grid.",
    key="electricity_rate"
)

feed_in_tariff = st.sidebar.number_input(
    "Solar Export Rate ($/kWh)",
    min_value=0.0,
    value=0.05,
    step=0.01,
    help="The credit received for exporting excess solar electricity.",
    key="feed_in_tariff"
)

with st.sidebar.expander("⚙️ Advanced Settings"):

    performance = st.slider(
        "Solar System Performance (%)",
        min_value=50,
        max_value=100,
        value=80,
        help="Estimated solar system performance after energy losses.",
        key="performance"
    )

    daytime_usage = st.slider(
        "Daytime Electricity Usage (%)",
        min_value=0,
        max_value=100,
        value=60,
        help="The share of electricity consumed during solar generation hours.",
        key="daytime_usage"
    )


# Reset dashboard filters

def reset_filters():

    filter_keys = [
        "station",
        "year",
        "period",
        "frequency",
        "solar_size",
        "daily_usage",
        "electricity_rate",
        "feed_in_tariff",
        "performance",
        "daytime_usage"
    ]

    for key in list(st.session_state.keys()):

        if key in filter_keys or key.startswith("date_range_"):
            del st.session_state[key]


st.sidebar.button(
    "🔄 Reset Filters",
    on_click=reset_filters,
    width="stretch"
)


# ==================================================
# 7. SOLAR AND FINANCIAL CALCULATIONS
# ==================================================

energy_df = filtered_df.copy()

# Estimate solar electricity generation

energy_df["solar_generation"] = (
    energy_df["solar_mj_m2"] / 3.6
    * solar_size
    * (performance / 100)
)

# Calculate solar electricity consumed at home

energy_df["solar_used"] = energy_df["solar_generation"].clip(
    upper=daily_usage * (daytime_usage / 100)
)

# Calculate electricity purchased from the grid

energy_df["grid_usage"] = (
    daily_usage - energy_df["solar_used"]
)

# Calculate excess solar electricity exported

energy_df["solar_export"] = (
    energy_df["solar_generation"] - energy_df["solar_used"]
)

# Calculate electricity cost without solar

energy_df["cost_without_solar"] = (
    daily_usage * electricity_rate
)

# Calculate savings from solar consumption

energy_df["direct_savings"] = (
    energy_df["solar_used"] * electricity_rate
)

# Calculate credits from solar exports

energy_df["export_credit"] = (
    energy_df["solar_export"] * feed_in_tariff
)

# Calculate electricity cost with solar

energy_df["cost_with_solar"] = (
    energy_df["grid_usage"] * electricity_rate
    - energy_df["export_credit"]
)

# Calculate total financial savings

energy_df["savings"] = (
    energy_df["direct_savings"]
    + energy_df["export_credit"]
)


# ==================================================
# 8. DATA AGGREGATION
# ==================================================

frequency_mapping = {
    "Daily": "D",
    "Weekly": "W-MON",
    "Monthly": "MS"
}

energy_summary = (
    energy_df
    .set_index("date")
    .resample(
        frequency_mapping[frequency],
        closed="left",
        label="left"
    )[["solar_generation", "grid_usage"]]
    .sum(min_count=1)
    .reset_index()
)

monthly_df = (
    energy_df
    .set_index("date")
    .resample("MS")
    .agg({
        "solar_generation": "sum",
        "solar_used": "sum",
        "grid_usage": "sum",
        "solar_export": "sum",
        "savings": "sum",
        "station_id": "count"
    })
    .reset_index()
)

monthly_df.rename(
    columns={"station_id": "recorded_days"},
    inplace=True
)

monthly_df = monthly_df[
    monthly_df["recorded_days"] > 0
].copy()

monthly_df["month_number"] = monthly_df["date"].dt.month

monthly_df["month_name"] = monthly_df["date"].dt.strftime("%B")

monthly_df["complete_month"] = (
    monthly_df["recorded_days"]
    == monthly_df["date"].dt.days_in_month
)

complete_months = monthly_df[
    monthly_df["complete_month"]
].copy()


# ==================================================
# 9. SUMMARY CARD CALCULATIONS
# ==================================================

total_savings = energy_df["savings"].sum()

total_generation = energy_df["solar_generation"].sum()

total_solar_used = energy_df["solar_used"].sum()

total_grid_usage = energy_df["grid_usage"].sum()

total_export_credit = energy_df["export_credit"].sum()

direct_savings = energy_df["direct_savings"].sum()

without_solar = energy_df["cost_without_solar"].sum()

with_solar = energy_df["cost_with_solar"].sum()

average_daily_generation = energy_df["solar_generation"].mean()

grid_reduction = (
    total_solar_used / (total_solar_used + total_grid_usage)
) * 100

savings_percentage = (
    total_savings / without_solar * 100
    if without_solar > 0 else 0
)

# Identify the best performing complete month

if not complete_months.empty and complete_months["savings"].max() > 0:

    best_month_row = complete_months.loc[
        complete_months["savings"].idxmax()
    ]

    best_month = best_month_row["month_name"]
    best_month_savings = best_month_row["savings"]
    best_month_number = best_month_row["month_number"]

else:

    best_month = "N/A"
    best_month_savings = 0
    best_month_number = None


# ==================================================
# 10. DASHBOARD HEADER
# ==================================================

station_name = station_names.get(
    selected_station,
    selected_station
)

start_date = energy_df["date"].min()
end_date = energy_df["date"].max()

st.html(f"""
<div class="dashboard-header">
    <h1>Your Solar Savings Dashboard</h1>
    <p>See how solar energy could reduce your electricity costs.</p>
    <p>
        📍 {escape(str(station_name))}
        &nbsp; | &nbsp;
        📅 {start_date:%d %b %Y} – {end_date:%d %b %Y}
        &nbsp; | &nbsp;
        {len(energy_df)} days of data
    </p>
</div>
""")

st.caption(
    "Estimated household savings in Australian dollars. "
    "Use the sidebar to personalise your results."
)


# ==================================================
# 11. FOUR SUMMARY CARDS
# ==================================================

col1, col2, col3, col4 = st.columns(4)


# Card 1 - Monetary savings

with col1:

    with st.container(border=True, key="savings"):

        st.metric(
            "💰 Money Saved",
            f"${total_savings:,.2f}",
            help=(
                "Total estimated savings from using solar electricity "
                "and exporting excess energy."
            )
        )

        if without_solar > 0:
            st.caption(
                f"↓ {savings_percentage:.1f}% lower electricity costs"
            )
        else:
            st.caption("Includes solar export credits")


# Card 2 - Total solar generation

with col2:

    with st.container(border=True, key="generation"):

        st.metric(
            "☀️ Solar Generated",
            f"{total_generation:,.0f} kWh",
            help=(
                "Total estimated electricity generated by your "
                "solar panels during the selected period."
            )
        )

        st.caption(
            f"Average {average_daily_generation:.1f} kWh per day"
        )


# Card 3 - Best performing month

with col3:

    with st.container(border=True, key="bestmonth"):

        st.metric(
            "🏆 Best Month",
            best_month,
            help=(
                "The complete month with the highest estimated "
                "financial savings during the selected period."
            )
        )

        if best_month != "N/A":
            st.caption(
                f"${best_month_savings:,.2f} saved in {best_month}"
            )
        else:
            st.caption("No complete month with positive savings")


# Card 4 - Reduced grid dependency

with col4:

    with st.container(border=True, key="independence"):

        st.metric(
            "⚡ Less Grid Electricity",
            f"{grid_reduction:.1f}%",
            help=(
                "The percentage of household electricity "
                "requirements supplied directly by solar."
            )
        )

        st.caption(
            f"{total_solar_used:,.0f} kWh supplied by solar"
        )


st.write("")


# ==================================================
# 12. VISUALISATION 1 - GRID VS SOLAR GENERATION
# ==================================================

col1, col2 = st.columns(2)

with col1:

    with st.container(border=True):

        st.subheader(
            "⚡ Grid Usage vs Solar Generation",
            help=(
                "Compare how much electricity you purchase from "
                "the grid with how much your solar panels generate."
            )
        )

        st.caption("How much electricity do you generate and buy?")

        fig1 = go.Figure()

        fig1.add_trace(go.Bar(
            x=energy_summary["date"],
            y=energy_summary["grid_usage"],
            name="Purchased from Grid",
            marker_color="#3B82F6",
            hovertemplate=(
                "<b>Grid Electricity</b><br>"
                "%{x|%d %b %Y}<br>"
                "%{y:,.1f} kWh"
                "<extra></extra>"
            )
        ))

        fig1.add_trace(go.Bar(
            x=energy_summary["date"],
            y=energy_summary["solar_generation"],
            name="Solar Generated",
            marker_color="#F59E0B",
            hovertemplate=(
                "<b>Solar Electricity</b><br>"
                "%{x|%d %b %Y}<br>"
                "%{y:,.1f} kWh"
                "<extra></extra>"
            )
        ))

        fig1.update_layout(
            height=340,
            barmode="group",
            bargap=0.25,
            yaxis_title="Electricity (kWh)",
            hovermode="x unified",
            legend=dict(
                orientation="h",
                x=0.5,
                xanchor="center",
                y=-0.20
            ),
            margin=dict(l=10, r=10, t=15, b=30),
            plot_bgcolor="rgba(0,0,0,0)",
            paper_bgcolor="rgba(0,0,0,0)"
        )

        fig1.update_yaxes(
            gridcolor="rgba(128,128,128,0.15)",
            rangemode="tozero"
        )

        if frequency == "Monthly":
            fig1.update_xaxes(
                dtick="M1",
                tickformat="%b"
            )

        st.plotly_chart(
            fig1,
            width="stretch",
            config={"displayModeBar": False}
        )

        st.caption(
            "Solar generation includes electricity used at home "
            "and excess electricity exported to the grid."
        )


# ==================================================
# 13. VISUALISATION 2 - ELECTRICITY BILL BREAKDOWN
# ==================================================

with col2:

    with st.container(border=True):

        st.subheader(
            "💳 Your Electricity Bill Breakdown",
            help=(
                "See your original electricity cost, savings from "
                "using solar and credits earned from exporting energy."
            )
        )

        st.caption("See exactly where your money is being saved.")

        st.html(f"""
        <div class="bill-row"
             title="Estimated electricity cost without solar panels">

            <span>🏠 Original electricity cost</span>

            <span class="bill-amount" style="color:#F87171;">
                ${without_solar:,.2f}
            </span>

        </div>

        <div class="bill-row"
             title="Money saved by consuming your own solar electricity">

            <span>☀️ Savings from solar usage</span>

            <span class="bill-amount" style="color:#10B981;">
                − ${direct_savings:,.2f}
            </span>

        </div>

        <div class="bill-row"
             title="Credits earned by exporting excess solar energy">

            <span>💵 Solar export credits</span>

            <span class="bill-amount" style="color:#10B981;">
                − ${total_export_credit:,.2f}
            </span>

        </div>

        <div class="bill-row"
             title="Remaining electricity usage cost after export credits">

            <span><b>⚡ Final estimated cost</b></span>

            <span class="bill-amount" style="color:#3B82F6;">
                ${with_solar:,.2f}
            </span>

        </div>

        <div class="savings-highlight">

            <h2>${total_savings:,.2f}</h2>
            <p>Total estimated savings</p>

        </div>
        """)

        st.caption(
            "Fixed daily supply charges and installation costs are excluded."
        )


st.write("")


# ==================================================
# 14. VISUALISATION 3 - HOUSEHOLD ENERGY SOURCES
# ==================================================

col3, col4 = st.columns(2)

with col3:

    with st.container(border=True):

        st.subheader(
            "🏠 Where Does Your Electricity Come From?",
            help=(
                "Shows the percentage of household electricity "
                "supplied by solar panels and purchased from the grid."
            )
        )

        st.caption("Understand how independent you are from the grid.")

        fig3 = go.Figure(go.Pie(
            labels=["Solar Energy", "Grid Electricity"],
            values=[total_solar_used, total_grid_usage],
            hole=0.68,
            sort=False,
            marker=dict(
                colors=["#10B981", "#3B82F6"],
                line=dict(color="white", width=3)
            ),
            textinfo="percent",
            textfont=dict(size=16, color="white"),
            hovertemplate=(
                "<b>%{label}</b><br>"
                "Electricity: %{value:,.1f} kWh<br>"
                "Percentage: %{percent}"
                "<extra></extra>"
            )
        ))

        fig3.update_layout(
            height=340,
            annotations=[dict(
                text=f"<b>{grid_reduction:.1f}%</b><br>Solar",
                x=0.5,
                y=0.5,
                font_size=24,
                showarrow=False
            )],
            legend=dict(
                orientation="h",
                x=0.5,
                xanchor="center",
                y=-0.12
            ),
            margin=dict(l=20, r=20, t=15, b=30),
            paper_bgcolor="rgba(0,0,0,0)"
        )

        st.plotly_chart(
            fig3,
            width="stretch",
            config={"displayModeBar": False}
        )

        st.caption(
            f"Solar could supply {grid_reduction:.1f}% of your "
            f"household electricity needs."
        )


# ==================================================
# 15. VISUALISATION 4 - MONTHLY SAVINGS CALENDAR
# ==================================================

with col4:

    with st.container(border=True):

        st.subheader(
            "📅 Your Monthly Savings Calendar",
            help=(
                "Each coloured tile represents the estimated money "
                "saved during that month. Darker green indicates "
                "higher savings. Hover over a month for more details."
            )
        )

        st.caption("Discover which months save you the most money.")

        max_savings = monthly_df["savings"].max()

        calendar_html = '<div class="calendar-grid">'

        for month_number in range(1, 13):

            month_name = calendar.month_abbr[month_number]

            month_data = monthly_df[
                monthly_df["month_number"] == month_number
            ]

            if not month_data.empty:

                month_row = month_data.iloc[0]

                savings = month_row["savings"]
                generation = month_row["solar_generation"]
                grid_usage = month_row["grid_usage"]
                recorded_days = int(month_row["recorded_days"])

                ratio = savings / max_savings if max_savings > 0 else 0

                # Assign colours based on relative monthly savings

                if ratio >= 0.90:
                    background = "#047857"
                    text_color = "#FFFFFF"

                elif ratio >= 0.70:
                    background = "#059669"
                    text_color = "#FFFFFF"

                elif ratio >= 0.50:
                    background = "#6EE7B7"
                    text_color = "#064E3B"

                elif ratio >= 0.30:
                    background = "#A7F3D0"
                    text_color = "#064E3B"

                else:
                    background = "#D1FAE5"
                    text_color = "#065F46"

                # Highlight the best performing month

                if month_number == best_month_number:
                    month_label = f"🏆 {month_name}"
                else:
                    month_label = month_name

                # Identify incomplete months

                if not month_row["complete_month"]:
                    month_label += "*"

                # Define interactive tooltip

                tooltip = (
                    f"{calendar.month_name[month_number]} | "
                    f"Savings: ${savings:,.2f} | "
                    f"Solar generated: {generation:,.1f} kWh | "
                    f"Grid usage: {grid_usage:,.1f} kWh | "
                    f"Days included: {recorded_days}"
                )

                calendar_html += (
                    f'<div class="month-tile" '
                    f'style="background:{background};color:{text_color};" '
                    f'title="{escape(tooltip)}">'
                    f'<div class="month-name">{month_label}</div>'
                    f'<div class="month-value">${savings:,.0f}</div>'
                    f'</div>'
                )

            else:

                calendar_html += (
                    '<div class="month-tile" '
                    'style="background:#E2E8F0;color:#64748B;" '
                    'title="No available records for this month">'
                    f'<div class="month-name">{month_name}</div>'
                    '<div class="month-value">–</div>'
                    '</div>'
                )

        calendar_html += '</div>'

        # Render savings calendar

        st.html(calendar_html)

        # Render calendar legend using HTML directly

        st.html("""
        <div class="calendar-legend">

            <div class="legend-item">
                <span class="legend-box"
                      style="background:#D1FAE5;"></span>
                <span>Lower savings</span>
            </div>

            <div class="legend-item">
                <span class="legend-box"
                      style="background:#6EE7B7;"></span>
                <span>Moderate savings</span>
            </div>

            <div class="legend-item">
                <span class="legend-box"
                      style="background:#047857;"></span>
                <span>Higher savings</span>
            </div>

            <div class="legend-item">
                <span class="legend-box"
                      style="background:#E2E8F0;"></span>
                <span>No data</span>
            </div>

        </div>
        """)

        if best_month != "N/A":

            st.caption(
                f"🏆 {best_month} was your best complete month, "
                f"with estimated savings of AUD {best_month_savings:,.2f}."
            )

        st.caption(
            r"\* Partial month. Grey indicates dates outside the "
            "selected period or unavailable data."
        )


# ==================================================
# 16. SIDEBAR DOWNLOAD OPTION
# ==================================================

st.sidebar.divider()

st.sidebar.download_button(
    label="📥 Download Savings Report",
    data=energy_df.to_csv(index=False),
    file_name="solar_savings_report.csv",
    mime="text/csv",
    width="stretch"
)


# ==================================================
# 17. FOOTER
# ==================================================

st.divider()

st.caption(
    "Weather data supplied by the Australian Bureau of Meteorology. "
    "Solar generation, grid consumption and financial savings are "
    "estimates based on household assumptions and historical solar "
    "exposure. Actual results depend on electricity consumption, "
    "panel orientation, shading and electricity tariffs. "
    "The model assumes no battery storage and unrestricted solar exports."
)