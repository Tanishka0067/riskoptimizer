# RiskOptimizer Architecture

```mermaid
flowchart TD
    A[Infrastructure JSON] --> B[Validation and parsing]
    B --> C[Dependency graph]
    C --> D[Failure impact tracer]
    E[Mitigation options JSON] --> F[Expected loss calculator]
    G[Business cost assumptions] --> F
    D --> H[Failure scenario output]
    F --> I[Mitigation comparison]
    I --> J[Hard constraint checker]
    J --> K[Ranked recommendation]
    H --> L[CLI and JSON report]
    K --> L
```

## Data flow

1. Read and validate components, probabilities, recovery times, and dependencies.
2. Build reverse dependency links for failure propagation.
3. Trace a selected failed component through essential and optional edges.
4. Calculate expected financial loss for the explicitly labelled customer-visible outage scenario.
5. Add mitigation costs on the same 30-day comparison basis.
6. Reject options that violate the configured RTO or monthly mitigation budget.
7. Print a human-readable result and save a JSON report.
