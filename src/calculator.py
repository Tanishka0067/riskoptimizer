"""Deterministic financial calculations for the supplied scenario."""

def expected_incident_loss(
    probability: float,
    downtime_hours: float,
    loss_per_hour: float,
    recovery_work_cost_per_hour: float = 0,
    contractual_penalty_per_incident: float = 0
) -> float:
    """Expected incident loss over the analysis period.

    Includes customer/business downtime loss, incident recovery labour,
    and a contractual penalty if one is supplied.
    """
    if not 0 <= probability <= 1:
        raise ValueError("Probability must be between 0 and 1.")
    if downtime_hours < 0 or loss_per_hour < 0:
        raise ValueError("Downtime and hourly loss cannot be negative.")
    if recovery_work_cost_per_hour < 0 or contractual_penalty_per_incident < 0:
        raise ValueError("Recovery labour cost and penalties cannot be negative.")

    cost_per_incident = (
        downtime_hours * loss_per_hour
        + downtime_hours * recovery_work_cost_per_hour
        + contractual_penalty_per_incident
    )
    return probability * cost_per_incident


def total_option_cost(
    expected_loss: float,
    monthly_mitigation_cost: float,
    setup_cost: float = 0,
    engineering_hours: float = 0,
    engineering_cost_per_hour: float = 0,
    additional_monthly_operating_cost: float = 0,
    amortization_months: int = 12
) -> dict:
    """Compare costs on a monthly basis.

    Setup cost is spread across amortization_months for fair monthly comparison.
    Engineering time and additional operating cost are included explicitly.
    """
    if amortization_months <= 0:
        raise ValueError("Amortization months must be greater than zero.")
    if min(expected_loss, monthly_mitigation_cost, setup_cost, engineering_hours,
           engineering_cost_per_hour, additional_monthly_operating_cost) < 0:
        raise ValueError("Costs and hours cannot be negative.")

    monthly_setup = setup_cost / amortization_months
    monthly_engineering = engineering_hours * engineering_cost_per_hour
    mitigation = (
        monthly_mitigation_cost
        + monthly_setup
        + monthly_engineering
        + additional_monthly_operating_cost
    )

    return {
        "expected_incident_loss": round(expected_loss, 2),
        "monthly_mitigation_cost": round(monthly_mitigation_cost, 2),
        "monthly_setup_cost_amortized": round(monthly_setup, 2),
        "monthly_engineering_cost": round(monthly_engineering, 2),
        "additional_monthly_operating_cost": round(additional_monthly_operating_cost, 2),
        "mitigation_total": round(mitigation, 2),
        "combined_total": round(expected_loss + mitigation, 2)
    }
