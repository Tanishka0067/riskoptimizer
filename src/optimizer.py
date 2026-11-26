"""Compare options, apply hard constraints, and rank feasible options."""

from .calculator import expected_incident_loss, total_option_cost


def evaluate_options(
    options,
    baseline_probability,
    hourly_loss,
    engineering_cost_per_hour=100,
    recovery_work_cost_per_hour=0,
    contractual_penalty_per_incident=0,
    additional_monthly_operating_cost=0,
    rto_minutes=None,
    monthly_budget=None,
    amortization_months=12
):
    results = []

    for option in options:
        probability = baseline_probability * float(option.get("probability_multiplier", 1))
        probability = min(probability, 1.0)
        recovery_hours = float(option["recovery_hours"])

        incident_loss = expected_incident_loss(
            probability,
            recovery_hours,
            hourly_loss,
            recovery_work_cost_per_hour=recovery_work_cost_per_hour,
            contractual_penalty_per_incident=contractual_penalty_per_incident
        )

        costs = total_option_cost(
            expected_loss=incident_loss,
            monthly_mitigation_cost=float(option.get("monthly_cost", 0)),
            setup_cost=float(option.get("setup_cost", 0)),
            engineering_hours=float(option.get("engineering_hours_per_month", 0)),
            engineering_cost_per_hour=engineering_cost_per_hour,
            additional_monthly_operating_cost=(
                additional_monthly_operating_cost
                + float(option.get("additional_monthly_operating_cost", 0))
            ),
            amortization_months=amortization_months
        )

        violations = []
        if rto_minutes is not None and recovery_hours * 60 > rto_minutes:
            violations.append(
                f"Recovery time {recovery_hours * 60:g} min exceeds RTO {rto_minutes:g} min"
            )
        if monthly_budget is not None and costs["mitigation_total"] > monthly_budget:
            violations.append(
                f"Mitigation cost ${costs['mitigation_total']:.2f} exceeds budget ${monthly_budget:.2f}"
            )

        results.append({
            "id": option["id"],
            "name": option["name"],
            "description": option.get("description", ""),
            "remaining_probability": round(probability, 6),
            "recovery_hours": recovery_hours,
            "recovery_minutes": round(recovery_hours * 60, 2),
            **costs,
            "feasible": len(violations) == 0,
            "violations": violations
        })

    results.sort(key=lambda item: (
        not item["feasible"],
        item["combined_total"] if item["feasible"] else float("inf"),
        item["combined_total"]
    ))

    feasible = [item for item in results if item["feasible"]]
    recommendation = feasible[0] if feasible else None

    return {
        "options": results,
        "recommendation": recommendation,
        "message": (
            f"Recommend {recommendation['name']} because it has the lowest "
            f"combined expected monthly cost among options meeting all constraints."
            if recommendation else
            "No option satisfies every hard constraint. Revise the budget, RTO, or options."
        )
    }
