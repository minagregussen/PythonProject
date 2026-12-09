import pandas as pd
from pathlib import Path

# Load production parameters
def load_production_parameters():
    file_path = Path(__file__).parent / "data" / "production_parameters.csv"

    production = pd.read_csv(file_path)

    parameters = dict(zip(production["parameter"], production["value"]))

    return parameters

# Calculate production and electricity consumption
def calculate_production(parameters):

    annual_production = parameters["annual_production"]
    energy_per_m3 = parameters["energy_per_m3"]
    production_days = parameters["production_days"]
    operating_hours = parameters["operating_hours"]
    idle_power = parameters["idle_power"]
    startup_energy = parameters["startup_energy"]

    # Production capacity
    daily_production = annual_production / production_days
    hourly_production = daily_production / operating_hours
    annual_operating_hours = production_days * operating_hours

    # Active electricity consumption
    annual_energy = annual_production * energy_per_m3
    daily_energy = daily_production * energy_per_m3
    power_demand = daily_energy / operating_hours

    # Idle electricity consumption
    idle_hours = 24 - operating_hours
    daily_idle_energy = idle_power * idle_hours
    annual_idle_energy = daily_idle_energy * production_days

    # Startup electricity consumption
    annual_startup_energy = startup_energy * production_days

    # Total electricity consumption
    total_annual_energy = (
        annual_energy
        + annual_idle_energy
        + annual_startup_energy
    )

    total_annual_energy_gwh = total_annual_energy / 1_000_000
    total_daily_energy = total_annual_energy / production_days
    total_energy_per_m3 = total_annual_energy / annual_production

    return {
        "annual_production": annual_production,
        "daily_production": daily_production,
        "hourly_production": hourly_production,
        "annual_operating_hours": annual_operating_hours,
        "annual_energy": annual_energy,
        "daily_energy": daily_energy,
        "power_demand": power_demand,
        "annual_idle_energy": annual_idle_energy,
        "annual_startup_energy": annual_startup_energy,
        "total_annual_energy": total_annual_energy,
        "total_annual_energy_gwh": total_annual_energy_gwh,
        "total_daily_energy": total_daily_energy,
        "total_energy_per_m3": total_energy_per_m3
    }


# Run production model independently
if __name__ == "__main__":
    parameters = load_production_parameters()
    results = calculate_production(parameters)

    for key, value in results.items():
        print(f"{key}: {value:,.2f}")
