import pytest
from src.calculator import expected_incident_loss, total_option_cost


def test_worked_example_no_change():
    assert expected_incident_loss(0.02, 2, 2000) == 80


def test_worked_example_runbook():
    assert expected_incident_loss(0.02, 0.5, 2000) == 20


def test_zero_probability_means_zero_expected_loss():
    assert expected_incident_loss(0, 5, 2000) == 0


def test_zero_downtime_means_zero_downtime_loss():
    assert expected_incident_loss(0.5, 0, 2000) == 0


def test_invalid_probability_rejected():
    with pytest.raises(ValueError):
        expected_incident_loss(1.5, 2, 2000)


def test_setup_and_engineering_costs_are_included():
    result = total_option_cost(
        expected_loss=10,
        monthly_mitigation_cost=20,
        setup_cost=120,
        engineering_hours=2,
        engineering_cost_per_hour=50,
        amortization_months=12
    )
    assert result["combined_total"] == 140


def test_recovery_labour_and_contractual_penalty_are_in_expected_loss():
    # 10% chance * (2h * $100 downtime + 2h * $20 recovery labour + $50 penalty)
    assert expected_incident_loss(
        0.10, 2, 100, recovery_work_cost_per_hour=20,
        contractual_penalty_per_incident=50
    ) == 35
