"""RiskOptimizer command-line application."""

import argparse
import json
from pathlib import Path

from .models import load_json, parse_components, parse_dependencies
from .graph import InfrastructureGraph
from .optimizer import evaluate_options
from .scenarios import run_scenarios


def money(value, currency):
    return f"{currency} {value:,.2f}"


def print_failure_report(graph, components, failed_id):
    result = graph.trace_failure(failed_id)
    print(f"\n=== FAILURE SCENARIO: {components[failed_id].name} ===")
    for component_id, status in result["status"].items():
        name = components[component_id].name
        print(f"- {name}: {status.upper()}")
        for reason in result["reasons"].get(component_id, []):
            print(f"    Reason: {reason}")
    print("Note: This traces dependency impact; it does not claim every affected")
    print("component causes a full customer-visible outage.")


def main():
    parser = argparse.ArgumentParser(description="RiskOptimizer prototype")
    parser.add_argument("--graph", default="data/infrastructure.json")
    parser.add_argument("--mitigations", default="data/mitigations.json")
    parser.add_argument("--failed", default="database",
                        help="Component ID to simulate, e.g. database/cache/queue")
    parser.add_argument("--rto", type=float, default=None,
                        help="Optional maximum recovery time in minutes")
    parser.add_argument("--budget", type=float, default=None,
                        help="Optional monthly mitigation budget")
    parser.add_argument("--output", default="outputs/report.json")
    args = parser.parse_args()

    infrastructure = load_json(args.graph)
    mitigation_data = load_json(args.mitigations)
    components = parse_components(infrastructure)
    dependencies = parse_dependencies(infrastructure, set(components))
    graph = InfrastructureGraph(components, dependencies)

    if args.failed not in components:
        parser.error(f"Unknown component '{args.failed}'. Available: {', '.join(components)}")

    print("=" * 62)
    print(" RISKOPTIMIZER | RELIABILITY AND COST ANALYSIS")
    print("=" * 62)
    print(f"Application: {infrastructure.get('name', 'Unnamed')}")
    print(f"Analysis period: {infrastructure.get('period_days', 30)} days")
    print_failure_report(graph, components, args.failed)

    # The worked example's 2% is explicitly a customer-visible database outage chance.
    # The program does not add unrelated component probabilities together.
    db = components.get("database")
    if db is None:
        parser.error("Worked-example optimizer requires a 'database' component.")

    business = infrastructure["business"]
    currency = business.get("currency", "USD")
    options = mitigation_data["options"]

    report = evaluate_options(
        options=options,
        baseline_probability=db.failure_probability,
        hourly_loss=float(business["full_outage_loss_per_hour"]),
        engineering_cost_per_hour=float(
            business.get("mitigation_engineering_cost_per_hour", 0)
        ),
        recovery_work_cost_per_hour=float(
            business.get("incident_recovery_engineering_cost_per_hour", 0)
        ),
        contractual_penalty_per_incident=float(
            business.get("contractual_penalty_per_incident", 0)
        ),
        additional_monthly_operating_cost=float(
            business.get("additional_monthly_operating_cost", 0)
        ),
        rto_minutes=args.rto,
        monthly_budget=args.budget
    )

    print("\n=== MITIGATION COMPARISON ===")
    print(f"{'Option':32} {'Risk loss':>12} {'Mitigation':>12} {'Total':>12} {'Status':>12}")
    for item in report["options"]:
        status = "FEASIBLE" if item["feasible"] else "REJECTED"
        print(
            f"{item['name'][:31]:32} "
            f"{money(item['expected_incident_loss'], currency):>12} "
            f"{money(item['mitigation_total'], currency):>12} "
            f"{money(item['combined_total'], currency):>12} "
            f"{status:>12}"
        )
        for violation in item["violations"]:
            print(f"    Constraint: {violation}")

    print("\n=== RECOMMENDATION ===")
    print(report["message"])
    if report["recommendation"]:
        chosen = report["recommendation"]
        print(f"Chosen option: {chosen['name']}")
        print(f"Remaining customer-outage probability: {chosen['remaining_probability'] * 100:.2f}% per analysis period")
        print(f"Recovery time: {chosen['recovery_minutes']:.0f} minutes")
        print(f"Combined expected monthly cost: {money(chosen['combined_total'], currency)}")

    print("\n=== ASSUMPTIONS AND LIMITATIONS ===")
    for note in infrastructure.get("notes", []):
        print(f"- {note}")
    for note in mitigation_data.get("notes", []):
        print(f"- {note}")
    print("- One relevant outage at most in the period; correlated failures are not modelled.")
    print("- The optimizer evaluates the database customer-outage scenario separately.")
    print("- Component impact tracing is deterministic; it is not a probability simulation.")

    output = {
        "application": infrastructure.get("name"),
        "period_days": infrastructure.get("period_days", 30),
        "failure_scenario": graph.trace_failure(args.failed),
        "mitigation_analysis": report,
        "additional_scenarios": run_scenarios(infrastructure),
        "assumptions": infrastructure.get("notes", []) + mitigation_data.get("notes", [])
    }
    output_path = Path(args.output)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(json.dumps(output, indent=2), encoding="utf-8")
    print(f"\nFull machine-readable report saved to: {output_path}")


if __name__ == "__main__":
    main()
