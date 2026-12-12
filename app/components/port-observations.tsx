"use client";

import Link from "next/link";
import { useState } from "react";
import observed from "@/examples/observed-port-activity/observed.json";
import { Eyebrow } from "./status";

const peers = Object.keys(observed.paired[0].omit) as Array<
  keyof (typeof observed.paired)[0]["omit"]
>;

function signed(value: number) {
  return (value > 0 ? "+" : "") + value.toFixed(2).replace("-", "−");
}

function downloadComparisons() {
  const content = new Blob([JSON.stringify(observed, null, 2)], {
    type: "application/json",
  });
  const link = document.createElement("a");
  link.href = URL.createObjectURL(content);
  link.download = "portwatch-comparisons.json";
  link.click();
  window.setTimeout(() => URL.revokeObjectURL(link.href), 1000);
}

export function PortObservations() {
  const [days, setDays] = useState(28);
  const [omitted, setOmitted] = useState("");
  const pair = observed.paired.find((r) => r.year === 2024 && r.days === days)!;
  const comparisons = observed.paired.filter((r) => r.days === days);
  const rows = observed.rows.filter((r) => r.year === 2024 && r.days === days);
  const baltimore = rows.find((row) => row.port === "Baltimore")!;
  const change = (row: typeof pair) =>
    omitted ? row.omit[omitted as keyof typeof row.omit] : row.difference;
  const range = comparisons.filter((r) => r.year < 2024).map(change);

  return (
    <section
      className="section section-rule port-study"
      id="port-activity"
      aria-labelledby="port-title"
    >
      <div className="section-heading split-heading">
        <div>
          <Eyebrow>Observed traffic · Baltimore</Eyebrow>
          <h2 id="port-title">How unusual was the fall in port calls?</h2>
        </div>
        <p>
          Compare daily ship calls after the March 26, 2024 bridge collapse with
          the preceding eight weeks. Each port uses its own baseline. Earlier
          years use the same calendar date.
        </p>
      </div>
      <div className="port-controls">
        <label>
          Days from March 26
          <select
            value={days}
            onChange={(event) => setDays(Number(event.target.value))}
          >
            {[28, 56, 84].map((n) => (
              <option value={n} key={n}>
                {n} days
              </option>
            ))}
          </select>
        </label>
        <label>
          Comparison ports
          <select
            value={omitted}
            onChange={(event) => setOmitted(event.target.value)}
          >
            <option value="">All three ports</option>
            {peers.map((port) => (
              <option key={port} value={port}>
                Exclude {port}
              </option>
            ))}
          </select>
        </label>
      </div>
      <p className="port-volume" aria-live="polite">
        Baltimore averaged <strong>{baltimore.pre_daily.toFixed(2)}</strong>{" "}
        calls per day before the collapse and{" "}
        <strong>{baltimore.post_daily.toFixed(2)}</strong> over the next {days}{" "}
        days.
      </p>
      <div className="port-results">
        <div>
          <p className="port-number" aria-live="polite">
            {signed(change(pair))} pp
          </p>
          <p>
            Baltimore’s percentage change minus the median change at the
            selected ports over {days} days. The same gap ranged from{" "}
            {signed(Math.min(...range))} to {signed(Math.max(...range))}{" "}
            percentage points in 2019–23.
          </p>
          <p className="port-context">
            The four weeks just before March 26 already differed from the
            previous four. Baltimore’s relative change against all three ports
            was {signed(pair.prior_gap)} points. Nearby ports may have received
            diverted traffic.
          </p>
        </div>
        <figure>
          <figcaption>
            Difference in daily call growth · percentage points
          </figcaption>
          <ol aria-label="Matched calendar comparisons">
            {comparisons.map((r) => {
              const gap = change(r);
              // Display a common scale centered at zero for every period and peer choice.
              return (
                <li
                  key={r.year}
                  className={r.year === 2024 ? "port-highlight" : ""}
                >
                  <span>{r.year}</span>
                  <svg
                    className="port-track"
                    viewBox="0 0 200 20"
                    preserveAspectRatio="none"
                    aria-hidden="true"
                  >
                    <line x1="100" x2="100" y1="0" y2="20" />
                    <rect
                      x={100 + Math.min(0, gap)}
                      width={Math.abs(gap)}
                      y="3"
                      height="14"
                    />
                  </svg>
                  <strong>{signed(gap)}</strong>
                </li>
              );
            })}
          </ol>
        </figure>
      </div>
      <details>
        <summary>Inspect the call counts and daily averages for 2024</summary>
        <div className="port-scroll">
          <table>
            <caption>All four ports, including any omitted comparator</caption>
            <thead>
              <tr>
                <th scope="col">Port</th>
                <th scope="col">Prior 56 days</th>
                <th scope="col">Next {days} days</th>
                <th scope="col">Before / day</th>
                <th scope="col">After / day</th>
                <th scope="col">Change</th>
              </tr>
            </thead>
            <tbody>
              {rows.map((r) => (
                <tr key={r.port}>
                  <th scope="row">
                    {r.port}
                    {omitted === r.port ? " (excluded)" : ""}
                  </th>
                  <td>{r.pre_calls}</td>
                  <td>{r.post_calls}</td>
                  <td>{r.pre_daily.toFixed(2)}</td>
                  <td>{r.post_daily.toFixed(2)}</td>
                  <td>{signed(r.change)}%</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </details>
      <p className="port-context">
        PortWatch measures vessel traffic. The linked scenario explores how an
        assumed access shock might reach manufacturers through a supply network.
      </p>
      <div className="port-links">
        <Link className="text-link" href="/cases/baltimore-port-restress">
          Trace the modeled supply chain →
        </Link>
        <button type="button" onClick={downloadComparisons}>
          Download comparisons
        </button>
        <a href="https://portwatch.imf.org/">IMF PortWatch</a>
        <a href="https://www.ntsb.gov/investigations/Pages/DCA24MM031.aspx">
          Event record
        </a>
      </div>
    </section>
  );
}
