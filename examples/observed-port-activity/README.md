# Baltimore port calls around March 26

How did Baltimore’s daily vessel traffic change around the [Francis Scott Key Bridge collapse](https://www.ntsb.gov/investigations/Pages/DCA24MM031.aspx)? The comparison follows four US ports, with one date and one set of observation windows in each of six calendar years. It uses [IMF PortWatch](https://portwatch.imf.org/) counts derived from vessel tracking.

![Three declines in Baltimore's relative port-call growth, each outside the 2019–23 calendar range](comparison.svg)

Baltimore recorded **298 calls in the 56 days before the collapse** and **30 in the following 28 days**, including March 26. That is 5.32 versus 1.07 calls per day, a 79.87% drop. The median growth rate of the three comparison ports was +0.51%. Subtracting the median gives a gap of −80.38 percentage points.

| Days from March 26 | Baltimore change | Median of three peers | Relative gap | 2019–23 gaps | Omit one peer at a time |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 28 | −79.87% | +0.51% | −80.38 pp | −5.88 to +8.14 pp | −80.82 to −77.76 pp |
| 56 | −72.82% | +1.89% | −74.71 pp | −13.79 to +9.45 pp | −77.01 to −73.76 pp |
| 84 | −56.15% | +1.57% | −57.72 pp | −19.81 to +3.04 pp | −60.45 to −55.49 pp |

Each post-event window begins on the same day. The table describes cumulative averages. The previous four weeks compared with the four before them already show a +10.65 point relative shift. The comparison ports could have received rerouted traffic, and the five earlier years include a pandemic. The observations establish the scale of a traffic disruption. The [supply-chain scenario](../../content/cases/baltimore-port-restress/README.md) makes additional assumptions about capacity, downstream links and responses.

## Trace the comparison

- [Protocol and sensitivity checks](PROTOCOL.md) · [480 complete port-weeks](weeks.csv) · [Daily-source queries and digests](sources.json)
- [18 matched windows and 72 port summaries](observed.json) · [Reconstruction](replay.py) · [Independent rational-arithmetic checks](test_replay.py)

The weekly file aggregates 3,360 port-days from PortWatch’s Daily Ports Data, retrieved on 12 December 2026. The four rows per calendar week correspond to Baltimore, New York-New Jersey, Norfolk and Philadelphia. The source can revise historical observations. Each annual receipt hashes the contributing daily rows in port-ID and date order.

From the repository root, run the offline checks with Python 3.11 or newer.

```sh
python examples/observed-port-activity/replay.py --check
python -m unittest discover -s examples/observed-port-activity -v
```

To compare the frozen weekly totals with the current service, install Requests in a virtual environment and run the separate source check. It leaves the frozen files intact by default.

```sh
python -m pip install requests
python examples/observed-port-activity/fetch.py
```

To intentionally refresh the data vintage, run the fetcher with `--write`, then run `replay.py` without `--check` and `figure.py`. Inspect the changes to both the table and the interactive view before publishing.
