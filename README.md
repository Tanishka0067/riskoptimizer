# RiskOptimizer

A small, deterministic prototype that reads an infrastructure dependency graph, traces failure impact, estimates expected financial loss, compares mitigation choices, applies hard constraints, and recommends the lowest-cost feasible option.

## 1. What it demonstrates

- JSON infrastructure graph with essential and optional dependencies.
- Reverse dependency traversal to identify downstream impact.
- `FAILED`, `UNAVAILABLE`, and `DEGRADED` states.
- Expected incident loss: `probability × downtime_hours × loss_per_hour`.
- Mitigation cost including monthly bills, amortized setup cost, and engineering time.
- Ranking of options and hard RTO/budget checks.
- Machine-readable JSON output.
- Automated tests for arithmetic, graph impact, and constraints.

## 2. Requirements

- Python 3.10+
- pytest (for tests)

No cloud account or external service is required. This prototype simulates infrastructure behaviour from input data; it does not provision AWS or inspect live systems.

## 3. Run it

From the `riskoptimizer` directory:

```bash
python -m venv .venv
```

Windows PowerShell:

```powershell
.venv\\Scripts\\Activate.ps1
```

macOS/Linux:

```bash
source .venv/bin/activate
```

Install test dependency:

```bash
pip install -r requirements.txt
```

Run the worked example:

```bash
python -m src.main
```

Simulate a Redis/cache failure:

```bash
python -m src.main --failed cache
```

Simulate a queue failure:

```bash
python -m src.main --failed queue
```

Apply a 60-minute RTO and $100 monthly mitigation budget:

```bash
python -m src.main --rto 60 --budget 100
```

The full report is written to `outputs/report.json`.

## 4. Expected worked-example result

The supplied database scenario uses:

- Customer-visible outage probability: 2% over 30 days.
- Full-outage business loss: $2,000/hour.
- No change: 2-hour recovery.
- Runbook: 30-minute recovery.
- Managed failover: 0.5% customer-visible outage probability and 30-minute recovery.

| Choice | Expected incident loss | Mitigation cost | Combined 30-day cost |
|---|---:|---:|---:|
| Do nothing | $80 | $0 | $80 |
| Monitoring/runbook | $20 | $20 | $40 |
| Managed failover | $5 | $250 | $255 |

The default recommendation is monitoring and a recovery runbook at $40 expected cost per 30-day period.

**Important period note:** the worked example treats its mitigation costs as monthly costs and compares them over 30 days. The implementation amortizes optional one-time setup costs over 12 months if setup costs are added.

## 5. Graph direction

Each dependency entry says:

```json
{
  "component": "api",
  "depends_on": "database",
  "essential": true
}
```

This means API depends on the database. During failure tracing, the program follows the reverse direction: database failure can affect API.

- Essential dependency failure: dependent service becomes unavailable.
- Optional dependency failure: dependent service becomes degraded.
- Unavailable takes precedence over degraded if multiple dependency paths affect a service.

This is a deliberately small dependency model. It does not yet model quorum, thresholds, AND/OR dependencies, load-balanced pools, or recovery paths.

## 6. Important modelling choices

### Component failure vs customer-visible outage

A component failure probability is not automatically a customer-visible outage probability. A cache can fail while the application continues in degraded mode. The optimizer therefore uses the database's explicitly labelled `customer_outage` probability for the supplied financial worked example. It does not add all component probabilities together.

### Probability and time window

All supplied probabilities are illustrative assumptions for the 30-day analysis period. They are not measured cloud provider reliability figures. The expected-loss formula assumes no more than one relevant incident in the period, as in the assignment's worked example.

### Redundancy and failover

The graph does not assume replicas or failover unless an input explicitly describes their effect. In the sample mitigation data, managed failover uses a probability multiplier of 0.25 as a transparent scenario assumption. This is not a provider guarantee and should be replaced with measured or vendor-supported evidence in a real deployment.

### Costs

The model includes expected downtime loss, incident recovery labour, contractual penalties, monthly mitigation bills, amortized setup costs, mitigation engineering time, and additional monthly operating expenses. These inputs are configurable in `data/infrastructure.json` and `data/mitigations.json`. The sample sets incident recovery labour, penalties, and extra operating costs to zero so the worked-example totals remain exactly $80, $40, and $255. Optional setup cost is amortized over 12 months.

### RTO

RTO is a hard maximum recovery-time target. An option exceeding it is rejected even if its financial total is lower. The sample options all take 30 minutes or more, so a 15-minute RTO makes all three infeasible.

### Correlation and uncertainty

Correlated failures, multiple incidents, confidence intervals, and probability distributions are not implemented. The result is a deterministic decision aid, not a guarantee or a complete reliability model.

## 7. Tests

Run:

```bash
pytest -q
```

Tests cover:
- Worked-example arithmetic.
- Zero probability and zero downtime.
- Invalid probabilities.
- Setup and engineering cost arithmetic.
- Database, cache, and queue failure propagation.
- Unknown component handling.
- RTO and budget rejection.
- Option recommendation.

## 8. Architecture

```mermaid
flowchart TD
    A[Infrastructure JSON] --> B[Input validation]
    B --> C[Dependency graph]
    C --> D[Failure impact tracer]
    E[Mitigation JSON] --> F[Cost and probability model]
    G[Business loss assumptions] --> F
    D --> H[Scenario report]
    F --> I[Option ranking]
    I --> J[Budget and RTO constraints]
    J --> K[Recommendation]
    H --> L[CLI and JSON output]
    K --> L
```

## 9. Sample scenario behaviour

1. **Database failure:** API and worker become unavailable because the database is an essential dependency. Frontend becomes unavailable because it depends on the API.
2. **Cache failure:** API and frontend become degraded because cache is optional.
3. **Queue failure:** API becomes degraded because queue is optional for the API's main request path; worker becomes unavailable because queue is essential for background processing.

These are logical dependency outcomes, not claims that every request or every user is affected identically.

## 10. AI tools and verification note

Suggested disclosure (edit this to match what you actually did):

> I used ChatGPT to help structure the prototype, explain reliability concepts, and review implementation ideas. I reviewed the formulas, ran the automated tests, checked the sample outputs against the assignment's worked example, and documented assumptions and limitations. All numerical calculations in the program are deterministic Python calculations; the LLM is not used to generate risk figures.

Only claim tests or checks you personally run and verify.

## 11. Before using this for real customers

- Replace illustrative probabilities with incident history or validated reliability data.
- Separate service-level failure rates from customer-visible outage rates.
- Model partial traffic impact and degraded-mode revenue loss.
- Add incident frequency distributions and correlated failures.
- Validate recovery assumptions with operational exercises.
- Include contractual penalties and all relevant operating costs.
- Model real replica health, failover detection, data loss, and recovery-point objectives.
- Have a reliability engineer review the graph and assumptions.
