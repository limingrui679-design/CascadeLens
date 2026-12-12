# CascadeLens

Trace a supply disruption through a network, compare responses and export a reproducible RiskPack. [Open the live workbench](https://cascadelens.limingrui2.chatgpt.site) · [Explore 16 cases](PROJECT_GUIDE.md#explore-all-16-cases) · [Methods](docs/METHODS.md)

[![How monitoring capacity changes exposure coverage and hindsight error](examples/monitoring-capacity/capacity.svg)](examples/monitoring-capacity/)

**One monitoring slot covered 36.0% of modeled cross-sector inputs. Three covered 72.4%.** These are next-year means across 15 industries and 24 years using the previous year's ranking. A three-year minimax rule had the smallest mean hindsight gap with three slots. Last year's rule led with one or two. [Inspect the nine comparisons](examples/monitoring-capacity/summary.csv) · [Replay the archived BEA workbook](examples/monitoring-capacity/)

## Run a scenario

```sh
pip install "cascadelens @ git+https://github.com/limingrui679-design/CascadeLens.git@v0.6.0"
cascadelens demo --out demo-riskpack
```

Open the [Suez scenario](content/cases/suez-route-restress/README.md) to compare rerouting and extra inventory. The demo exports the graph, assumptions and computed impacts in a checksummed RiskPack.

## Explore all 16 cases

[Case library and worked examples](PROJECT_GUIDE.md#explore-all-16-cases) · [Full project guide](PROJECT_GUIDE.md) · [CSV · GraphML · NetworkX import](docs/tutorials/02_bring_your_own_graph.md) · [Evidence and validation](docs/validation/README.md)

### Which intervention is worth its cost?

The intervention workbench and the SDK functions `policySwitches(frontier)` (TypeScript) and `policy_switches(frontier)` (Python) give switching values for the objective `cost + value × worst-case impact`. These thresholds identify a change in the winner across all feasible bundles. The existing `reversalThresholds` compare neighboring Pareto alternatives pairwise. For (cost, impact) of (0, 10), (6, 8), and (10, 0), all three are Pareto-efficient, but the middle bundle never minimizes the objective. The decision switches directly between the first and third at a value of 1 per impact unit. Exact ties at a switch may admit several optima.
