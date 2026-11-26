"""Small data helpers and input validation for RiskOptimizer."""

from dataclasses import dataclass
from typing import Dict, List, Any


@dataclass
class Component:
    id: str
    name: str
    failure_probability: float
    failure_probability_type: str
    recovery_hours: float


@dataclass
class Dependency:
    component: str
    depends_on: str
    essential: bool


def load_json(path: str) -> Dict[str, Any]:
    import json
    with open(path, "r", encoding="utf-8") as file:
        return json.load(file)


def parse_components(graph: Dict[str, Any]) -> Dict[str, Component]:
    result = {}
    for item in graph.get("components", []):
        component = Component(
            id=item["id"],
            name=item.get("name", item["id"]),
            failure_probability=float(item["failure_probability"]),
            failure_probability_type=item.get("failure_probability_type", "component"),
            recovery_hours=float(item["recovery_hours"])
        )
        if not 0 <= component.failure_probability <= 1:
            raise ValueError(f"Probability for {component.id} must be between 0 and 1.")
        if component.recovery_hours < 0:
            raise ValueError(f"Recovery hours for {component.id} cannot be negative.")
        if component.id in result:
            raise ValueError(f"Duplicate component id: {component.id}")
        result[component.id] = component
    return result


def parse_dependencies(graph: Dict[str, Any], component_ids: set) -> List[Dependency]:
    result = []
    seen = set()
    for item in graph.get("dependencies", []):
        parent = item["component"]
        dependency = item["depends_on"]
        if parent not in component_ids or dependency not in component_ids:
            raise ValueError(f"Unknown component in dependency: {parent} -> {dependency}")
        if parent == dependency:
            raise ValueError(f"Self-dependency is not allowed: {parent}")
        key = (parent, dependency)
        if key in seen:
            raise ValueError(f"Duplicate dependency: {parent} -> {dependency}")
        seen.add(key)
        result.append(Dependency(parent, dependency, bool(item["essential"])))
    return result
