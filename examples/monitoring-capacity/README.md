# Limited monitoring capacity

Which major input sectors should an analyst follow when one, two or three monitoring slots are available? This retrospective replay uses the archived [US Bureau of Economic Analysis direct-requirements workbook](../../content/snapshots/bea-2023-direct-requirements/partition-000001.manifest.json). Each coefficient measures commodity input per dollar of sector output. Comparisons cover 15 industries and 24 target years, 2000–2023, in a single published workbook vintage.

For each target year, candidates are other sectors observed in all three preceding years. The last-year rule maximizes captured coefficients in the final training year. The mean rule maximizes the three-year sum. Minimax enumerates baskets of size *k* and minimizes the largest historical gap to the best basket of the same size for each training year. Lexical sector order breaks ties. All three are evaluated on the following year. Sectors of the purchasing industry itself are excluded. The replay includes the same 360 industry-years for every rule and capacity.

[Coverage and regret summary](summary.csv) · [All 3,240 decisions](replay.csv) · [Replay code](replay.py)

Coverage divides captured coefficients by the sum of observed cross-industry coefficients for each industry-year. Regret is the realized best basket total minus the chosen total, measured per dollar of output. Each industry-year receives equal weight. The three-slot minimax advantage over last year is about 0.08 basis points on the regret metric. Sector exposure is a monitoring proxy. It does not estimate the probability of disruption or any firm-level savings.

```sh
python -m pip install 'openpyxl>=3.1,<4'
python examples/monitoring-capacity/replay.py --check
```

Run without `--check` to regenerate both CSV files. `plot.py` renders the figure from the summary using Matplotlib.
