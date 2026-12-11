import pytest

from production_model import (
    load_production_parameters,
    calculate_production
)


@pytest.fixture
def production():
    parameters = load_production_parameters()
    return calculate_production(parameters)


def test_daily_production(production):
    assert production["daily_production"] == pytest.approx(440)


def test_hourly_production(production):
    assert production["hourly_production"] == pytest.approx(27.5)


def test_annual_operating_hours(production):
    assert production["annual_operating_hours"] == pytest.approx(4000)


def test_power_demand(production):
    assert production["power_demand"] == pytest.approx(2750)


def test_annual_energy(production):
    assert production["annual_energy"] == pytest.approx(11_000_000)


def test_idle_energy(production):
    assert production["annual_idle_energy"] == pytest.approx(200_000)


def test_startup_energy(production):
    assert production["annual_startup_energy"] == pytest.approx(50_000)


def test_total_annual_energy(production):
    assert production["total_annual_energy_gwh"] == pytest.approx(11.25)