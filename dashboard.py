
import streamlit as st
import pandas as pd

from scheduler import find_cheapest_block

from risk_model import run_risk_analysis

from production_model import (
    load_production_parameters,
    calculate_production
)

from cost_model import (
    load_data,
    calculate_average_prices,
    calculate_annual_costs
)


# Page configuration
st.set_page_config(
    page_title="Industrial Location Decision Support",
    layout="wide"
)

st.title("Industrial Location Decision Support")

st.write(
    "Compare electricity costs, price risk and "
    "production opportunities across Norwegian price regions."
)

st.caption("Historical analysis period: 2022–2025")


# Analysis parameters
st.sidebar.header("Analysis parameters")

parameters = load_production_parameters()
production = calculate_production(parameters)

scenario = st.sidebar.radio(
    "Select analysis scenario",
    ["Custom factory", "Moelven Mjosbruket"]
)

if scenario == "Moelven Mjosbruket":
    annual_consumption = production["total_annual_energy_gwh"]

    st.sidebar.info(
        f"Estimated consumption: {annual_consumption:.2f} GWh"
    )
else:
    annual_consumption = st.sidebar.number_input(
        "Annual electricity consumption (GWh)",
        min_value=0.1,
        value=100.0
    )

price_threshold = st.sidebar.number_input(
    "High price threshold (NOK/kWh)",
    min_value=0.0,
    value=2.0,
    step=0.1
)


# Load historical electricity prices
@st.cache_data
def get_electricity_data():
    return load_data()


df = get_electricity_data()

start_date = "2022-01-01"
end_date = "2025-12-31"


# Calculate risk indicators and validate daily data coverage
try:
    risk_results = run_risk_analysis(
        df,
        start_date,
        end_date,
        annual_consumption,
        price_threshold
    )
except ValueError as error:
    st.error(str(error))
    st.stop()

risk_summary = risk_results["price_risk"]
historical_costs = risk_results["annual_costs"]
annual_cost_risk = risk_results["annual_cost_risk"]


# Calculate annual electricity costs
average_prices = calculate_average_prices(
    df, start_date, end_date
)

annual_costs = calculate_annual_costs(
    average_prices, annual_consumption
)

cheapest_region = annual_costs.idxmin()
most_expensive_region = annual_costs.idxmax()

cost_difference = annual_costs.max() - annual_costs.min()


# Dashboard navigation
location_tab, risk_tab, case_tab, schedule_tab = st.tabs([
    "Location analysis",
    "Risk analysis",
    "Industrial case",
    "Production scheduling"
])


# LOCATION ANALYSIS
with location_tab:
    st.header("Location analysis")

    col1, col2, col3, col4 = st.columns(4)

    col1.metric(
        "Annual consumption",
        f"{annual_consumption:.2f} GWh"
    )

    col2.metric(
        "Lowest-cost region",
        cheapest_region
    )

    col3.metric(
        "Estimated annual cost",
        f"{annual_costs.min() / 1_000_000:.2f} MNOK"
    )

    col4.metric(
        "Annual cost difference",
        f"{cost_difference / 1_000_000:.2f} MNOK"
    )

    st.subheader("Estimated annual electricity costs")

    st.bar_chart(
        (annual_costs / 1_000_000).rename("Million NOK")
    )

    st.info(
        f"{cheapest_region} has the lowest estimated electricity cost, "
        f"compared with {most_expensive_region}, which has the highest."
    )

    st.caption(
        "Based on historical electricity prices and constant "
        "electricity consumption. Excludes grid tariffs, "
        "taxes and electricity markup."
    )

    st.subheader("Regional cost comparison")

    st.dataframe(
        annual_costs.rename("Annual cost (NOK)").to_frame()
        .style.format("{:,.2f}")
    )

    # Monthly time-weighted electricity prices
    monthly_data = df[
        df["date"].between(start_date, end_date)
    ].copy()

    monthly_data["month"] = (
        pd.to_datetime(monthly_data["date"])
        .dt.to_period("M")
        .dt.to_timestamp()
    )

    monthly_data["duration_hours"] = (
        pd.to_datetime(monthly_data["time_end"], utc=True)
        - pd.to_datetime(monthly_data["time_start"], utc=True)
    ).dt.total_seconds() / 3600

    monthly_data["weighted_price"] = (
        monthly_data["NOK_per_kWh"]
        * monthly_data["duration_hours"]
    )

    monthly_prices = (
        monthly_data.groupby(["month", "region"])["weighted_price"].sum()
        / monthly_data.groupby(["month", "region"])["duration_hours"].sum()
    )

    monthly_prices = monthly_prices.unstack("region")

    st.subheader("Historical electricity prices")

    selected_regions = st.multiselect(
        "Select price regions",
        options=["NO1", "NO2", "NO3", "NO4", "NO5"],
        default=["NO1", "NO2", "NO3", "NO4", "NO5"]
    )

    if selected_regions:
        st.line_chart(monthly_prices[selected_regions])
    else:
        st.info("Select at least one price region.")

    st.caption(
        "Monthly time-weighted average electricity prices "
        "in NOK/kWh, 2022–2025."
    )


# RISK ANALYSIS
with risk_tab:
    st.header("Electricity price risk")

    col1, col2 = st.columns(2)

    with col1:
        st.subheader("Price volatility")

        st.bar_chart(
            risk_summary["Price volatility (NOK/kWh)"]
        )

    with col2:
        st.subheader("High price frequency")

        st.bar_chart(
            risk_summary["High price frequency (%)"]
        )

    st.caption(
        f"High prices are defined as prices above "
        f"{price_threshold:.2f} NOK/kWh."
    )

    st.subheader("Regional risk comparison")

    st.dataframe(risk_summary.round(4))

    st.subheader("Historical annual electricity costs")

    historical_costs_mnok = historical_costs.T / 1_000_000

    historical_costs_mnok.index = (
        historical_costs_mnok.index.astype(str)
    )

    st.line_chart(historical_costs_mnok)

    st.caption(
        "Estimated annual electricity costs in million NOK, "
        "assuming constant annual electricity consumption."
    )

    st.subheader("Annual cost risk (NOK)")

    st.dataframe(
        annual_cost_risk.style.format("{:,.2f}")
    )

    st.caption(
        "Historical risk indicators are not forecasts. "
        "Annual cost risk is based on four historical years."
    )


# INDUSTRIAL CASE
with case_tab:
    st.header("Industrial case: Moelven Mjosbruket")

    st.write(
        "An illustrative industrial case based on publicly "
        "available information and simulated production parameters."
    )

    col1, col2, col3 = st.columns(3)

    col1.metric(
        "Annual production",
        f"{production['annual_production']:,.0f} m³"
    )

    col2.metric(
        "Estimated annual consumption",
        f"{production['total_annual_energy_gwh']:.2f} GWh"
    )

    col3.metric(
        "Production power demand",
        f"{production['power_demand']:,.0f} kW"
    )

    st.subheader("Production profile")

    production_table = pd.DataFrame({
        "Parameter": [
            "Daily production (m³)",
            "Hourly production (m³)",
            "Annual operating hours",
            "Daily electricity consumption (kWh)",
            "Annual startup energy (kWh)",
            "Annual idle energy (kWh)"
        ],
        "Value": [
            production["daily_production"],
            production["hourly_production"],
            production["annual_operating_hours"],
            production["total_daily_energy"],
            production["annual_startup_energy"],
            production["annual_idle_energy"]
        ]
    })

    st.dataframe(
        production_table.style.format({"Value": "{:,.2f}"})
    )

    if scenario == "Moelven Mjosbruket":
        st.subheader("Location recommendation")

        st.metric(
            "Lowest-cost electricity region",
            cheapest_region
        )

        st.metric(
            "Annual cost difference between regions",
            f"{cost_difference / 1_000_000:.2f} MNOK"
        )
    else:
        st.info(
            "Select Moelven Mjosbruket in the sidebar "
            "to apply the factory's estimated consumption "
            "to the cost and risk analyses."
        )

    st.warning(
        "The estimated electricity consumption and costs "
        "do not represent the factory's actual measured "
        "consumption or electricity expenses."
    )

    st.caption(
        "Location recommendations are based on electricity "
        "costs only. Other factors, such as grid capacity, "
        "transport and labour costs, are not included."
    )

# PRODUCTION SCHEDULING
with schedule_tab:
    st.header("Production scheduling")

    st.write(
        "Identify the cheapest consecutive production "
        "hours based on historical electricity prices."
    )

    col1, col2, col3 = st.columns(3)

    region = col1.selectbox(
        "Price region",
        ["NO1", "NO2", "NO3", "NO4", "NO5"]
    )

    selected_date = col2.date_input(
        "Production date",
        value=pd.Timestamp("2024-01-15").date(),
        min_value=pd.Timestamp("2022-01-01").date(),
        max_value=pd.Timestamp("2025-12-31").date()
    )

    if scenario == "Moelven Mjosbruket":
        hours_needed = int(parameters["operating_hours"])

        col3.metric(
            "Production hours",
            hours_needed
        )
    else:
        hours_needed = col3.number_input(
            "Production hours",
            min_value=1,
            max_value=24,
            value=16,
            step=1
        )

    day = df[
        (df["region"] == region)
        & (df["date"] == str(selected_date))
    ].copy()

    if day.empty:
        st.warning("No electricity price data available.")

    else:
        day["start_utc"] = pd.to_datetime(
            day["time_start"], utc=True
        )

        day["end_utc"] = pd.to_datetime(
            day["time_end"], utc=True
        )

        day = day.sort_values("start_utc").reset_index(drop=True)

        durations = (
            day["end_utc"] - day["start_utc"]
        ).dt.total_seconds() / 3600

        consecutive = (
            day["start_utc"].iloc[1:].reset_index(drop=True)
            == day["end_utc"].iloc[:-1].reset_index(drop=True)
        ).all()

        if len(day) != 24 or not durations.eq(1).all() or not consecutive:
            st.warning(
                "Scheduling is unavailable for days with "
                "irregular electricity price intervals."
            )

        else:
            if scenario == "Moelven Mjosbruket":
                cheapest = find_cheapest_block(
                    day,
                    int(hours_needed),
                    earliest_start=int(parameters["earliest_start"]),
                    latest_start=int(parameters["latest_start"]),
                    start_interval=int(parameters["start_interval"])
                )
            else:
                cheapest = find_cheapest_block(
                    day, int(hours_needed)
                )

            cheapest_price = cheapest["NOK_per_kWh"].mean()
            daily_price = day["NOK_per_kWh"].mean()

            optimal_start = cheapest["time_start"].iloc[0][11:16]
            optimal_end = cheapest["time_end"].iloc[-1][11:16]

            col1, col2, col3 = st.columns(3)

            col1.metric(
                "Optimal production period",
                f"{optimal_start} - {optimal_end}"
            )

            col2.metric(
                "Optimal average price",
                f"{cheapest_price:.3f} NOK/kWh"
            )

            col3.metric(
                "Daily average price",
                f"{daily_price:.3f} NOK/kWh"
            )

            st.subheader("Hourly electricity prices")

            chart_data = day.copy()
            chart_data["Hour"] = (
                chart_data["time_start"].str[11:16]
            )

            st.bar_chart(
                chart_data.set_index("Hour")["NOK_per_kWh"]
            )

            st.subheader("Optimal production hours")

            st.dataframe(
                cheapest[[
                    "time_start",
                    "time_end",
                    "NOK_per_kWh"
                ]]
            )

            st.caption(
                "Historical scheduling analysis assuming "
                "constant electricity demand during production."
            )

            # Compare with standard production hours
            st.subheader("Potential electricity cost savings")

            if scenario == "Moelven Mjosbruket":
                standard_start = int(parameters["standard_start"])
            else:
                standard_start = 6

            if standard_start + hours_needed <= len(day):
                standard = day.iloc[
                    standard_start:standard_start + int(hours_needed)
                ]
                standard_price = standard["NOK_per_kWh"].mean()

                price_saving = standard_price - cheapest_price

                col1, col2, col3 = st.columns(3)

                col1.metric(
                    "Standard shift average price",
                    f"{standard_price:.3f} NOK/kWh"
                )

                col2.metric(
                    "Price saving",
                    f"{price_saving:.3f} NOK/kWh"
                )

                if standard_price > 0:
                    saving_percentage = (
                        price_saving / standard_price
                    ) * 100

                    col3.metric(
                        "Relative saving",
                        f"{saving_percentage:.2f}%"
                    )
                else:
                    col3.metric("Relative saving", "N/A")

                if scenario == "Moelven Mjosbruket":
                    power_demand = production["power_demand"]

                    shift_saving = (
                        price_saving
                        * power_demand
                        * hours_needed
                    )

                    st.metric(
                        "Estimated saving per shift",
                        f"{shift_saving:,.2f} NOK"
                    )

                    st.caption(
                        "Assumes constant production power demand. "
                        "Excludes additional labour and startup costs."
                    )

            else:
                st.info(
                    "The selected shift cannot start at "
                    "06:00 and finish on the same day."
                )