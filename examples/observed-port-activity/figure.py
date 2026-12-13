"""Draw the historical ranges and the 2024 event gaps on one percentage-point axis."""

from pathlib import Path


def figure(pairs):
    def pos(pp):
        return 652 + pp * 5.3

    parts = [
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 960 340" role="img" '
        'aria-labelledby="heading desc">',
        '<title id="heading">Baltimore calls relative to the median of three other ports</title>',
        '<desc id="desc">The 2024 gap lies below every same-date comparison from 2019 to '
        "2023 across all three observation periods.</desc>",
        '<rect width="960" height="340" rx="14" fill="#0a1714"/>',
        '<g fill="#eef7f1" font-family="Arial, sans-serif" font-size="18">',
        '<text x="32" y="42" font-size="26" font-weight="bold">Change in daily ship calls '
        "relative to nearby ports</text>",
        '<circle cx="39" cy="76" r="6" fill="#7cf2b5"/>',
        '<text x="55" y="82">2024 gap</text>',
        '<path d="M188 76h38" stroke="#8ed7ff" stroke-width="6"/>',
        '<text x="238" y="82">2019 to 2023 range</text>',
        '<text x="922" y="82" text-anchor="end" fill="#adc5bd">Percentage points</text>',
    ]
    for tick in (-80, -60, -40, -20, 0, 20):
        x = pos(tick)
        color = "#8baca2" if tick == 0 else "#28423b"
        parts.extend(
            [
                f'<path d="M{x} 108v146" stroke="{color}"/>',
                f'<text x="{x}" y="276" text-anchor="middle" fill="#adc5bd">{tick}</text>',
            ]
        )
    for idx, days in enumerate((28, 56, 84)):
        gaps = {r["year"]: r["difference"] for r in pairs if r["days"] == days}
        event = gaps.pop(2024)
        left, right = pos(min(gaps.values())), pos(max(gaps.values()))
        y = 128 + 52 * idx
        parts.extend(
            [
                f'<text x="32" y="{y + 6}">{days} days</text>',
                f'<path d="M{left} {y}H{right}" stroke="#8ed7ff" stroke-width="7"/>',
                f'<circle cx="{pos(event)}" cy="{y}" r="8" fill="#7cf2b5"/>',
                f'<text x="922" y="{y + 6}" fill="#7cf2b5" font-weight="bold" '
                f'text-anchor="end">{event:.2f} pp</text>',
            ]
        )
    parts.extend(
        [
            '<text x="32" y="314" fill="#adc5bd" font-size="16">IMF PortWatch  ·  '
            "Each port compared with its own 56 days before March 26</text>",
            "</g></svg>",
        ]
    )
    return "\n".join(parts) + "\n"


if __name__ == "__main__":
    import json

    here = Path(__file__).parent
    data = json.loads((here / "observed.json").read_text())
    (here / "comparison.svg").write_text(figure(data["paired"]))
