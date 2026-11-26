"""Run the required example failure scenarios."""

def run_scenarios(infrastructure):
    from .models import parse_components, parse_dependencies
    from .graph import InfrastructureGraph

    components = parse_components(infrastructure)
    dependencies = parse_dependencies(infrastructure, set(components))
    graph = InfrastructureGraph(components, dependencies)

    scenarios = []
    for component_id in ("database", "cache", "queue"):
        if component_id not in components:
            continue
        trace = graph.trace_failure(component_id)
        scenarios.append({
            "scenario": f"{components[component_id].name} failure",
            "failed_component": component_id,
            "impact": [
                {
                    "component": key,
                    "name": components[key].name,
                    "status": value,
                    "reasons": trace["reasons"].get(key, [])
                }
                for key, value in trace["status"].items()
            ]
        })
    return scenarios
