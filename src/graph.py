"""Dependency graph operations.

A dependency is stored as:
    component -> depends_on

For failure tracing we reverse that relationship:
    failed dependency -> components that depend on it
"""

from collections import defaultdict, deque


class InfrastructureGraph:
    def __init__(self, components, dependencies):
        self.components = components
        self.dependencies = dependencies
        self.dependents = defaultdict(list)

        for edge in dependencies:
            self.dependents[edge.depends_on].append(edge)

    def trace_failure(self, failed_component):
        """Return direct and downstream effects of one failed component.

        Essential dependency failure makes a component unavailable.
        Optional dependency failure makes it degraded.
        Unavailable dominates degraded if multiple paths affect a component.
        """
        if failed_component not in self.components:
            raise ValueError(f"Unknown failed component: {failed_component}")

        status = {failed_component: "failed"}
        reasons = {failed_component: ["The component itself has failed."]}
        queue = deque([failed_component])

        while queue:
            failed_or_affected = queue.popleft()
            current_status = status[failed_or_affected]

            for edge in self.dependents.get(failed_or_affected, []):
                parent = edge.component
                new_status = (
                    "unavailable"
                    if edge.essential and current_status in ("failed", "unavailable")
                    else "degraded"
                )

                old_status = status.get(parent)
                # Do not downgrade unavailable to degraded.
                if old_status == "unavailable":
                    continue
                if old_status == new_status:
                    continue
                if old_status == "degraded" and new_status == "degraded":
                    continue

                status[parent] = new_status
                dependency_name = self.components[failed_or_affected].name
                explanation = (
                    f"{dependency_name} failed or became unavailable; "
                    f"this is an {'essential' if edge.essential else 'optional'} dependency."
                )
                reasons.setdefault(parent, []).append(explanation)
                queue.append(parent)

        return {
            "failed_component": failed_component,
            "status": status,
            "reasons": reasons
        }
