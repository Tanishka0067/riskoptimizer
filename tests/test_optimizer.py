from src.optimizer import evaluate_options


OPTIONS = [
    {"id": "A", "name": "Do nothing", "monthly_cost": 0,
     "recovery_hours": 2, "probability_multiplier": 1},
    {"id": "B", "name": "Runbook", "monthly_cost": 20,
     "recovery_hours": 0.5, "probability_multiplier": 1},
    {"id": "C", "name": "Managed failover", "monthly_cost": 250,
     "recovery_hours": 0.5, "probability_multiplier": 0.25}
]


def test_worked_example_recommends_runbook():
    result = evaluate_options(OPTIONS, 0.02, 2000)
    assert result["recommendation"]["name"] == "Runbook"
    totals = {x["id"]: x["combined_total"] for x in result["options"]}
    assert totals == {"B": 40.0, "A": 80.0, "C": 255.0}


def test_rto_rejects_slow_recovery():
    result = evaluate_options(OPTIONS, 0.02, 2000, rto_minutes=15)
    assert all(not item["feasible"] for item in result["options"])
    assert result["recommendation"] is None


def test_budget_rejects_expensive_failover():
    result = evaluate_options(OPTIONS, 0.02, 2000, monthly_budget=100)
    by_id = {item["id"]: item for item in result["options"]}
    assert not by_id["C"]["feasible"]
    assert by_id["B"]["feasible"]
