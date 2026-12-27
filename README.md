# Data Collector

[Quant-Grade](https://github.com/Quant-Grade)  /  [Field guide](https://github.com/Quant-Grade/Quant-Grade/blob/main/projects/README.md)  /  Market microstructure

The CryptoSystems collection covers exchange observations, historical reconstruction and research reads. I wanted to replay an earlier decision without silently giving it the benefit of a correction that arrived later.

[**Download the offline demo**](https://raw.githubusercontent.com/Quant-Grade/QG-Data-Collector/main/demo.html) · [Project ZIP](https://github.com/Quant-Grade/QG-Data-Collector/archive/refs/heads/main.zip) · [Engineering notes](https://github.com/Quant-Grade/Quant-Grade/blob/main/projects/cryptosystems.md)

## Rebuild the minute as it was known

A late trade can change an old interval. Rebuilding from the retained observations preserves the rest of that minute. An expired or contradictory source leaves the correction unresolved.

![Execution → Receipt → Rebuild → Publication. Trade executed. Arrived after cutoff. Keep earlier view.](docs/decision.svg)

**Collection and replay components · synthetic clock.** The design notes describe the wider project. The public exercise isolates one behavior with sample data. Operational inputs and the wider implementation stay private.

Exchange time determines which minute owns a trade. Arrival time determines when a researcher could first have known about it. The system stores observations before building summaries. Preserving both clocks makes it possible to reconstruct the original view alongside a corrected one.

## What happens inside a closed minute

On a distinct arrival the microstructure collector saves the raw observation and marks the affected minute for recomputation together. Several closely spaced arrivals can be handled in one rebuild. The replacement uses the ordered observations still available for that minute. A count and a quality record accompany the new summary.

Take a minute with executions of two and three units. A one-unit trade arrives late. Writing a fresh one-unit aggregate loses five units. Adding one on every delivery introduces a different problem when the late message repeats. Rebuilding from distinct source observations gives six units in either delivery order.

<details>
<summary>Inspect the responsibilities</summary>

- **Collector** · Preserve event time, receipt time and the inputs used in a recomputation.
- **Market semantics** · Validate tick and contract units before calculating derived values. Keep age separate from completeness.
- **Sequence replay** · Use only material available at the decision cutoff and preserve the original sequence definition.

</details>

## Three systems a replay depends on

Collection owns the observations. Market Intel defines price increments, time windows and quality. The Sequence Workstation uses those inputs to evaluate an ordered path. A current correction can improve the reconstructed history while remaining unavailable to the original decision. That is why a timestamp for the corrected publication belongs beside the market timestamp.

## Replay a late trade

Save [demo.html](demo.html) with **Download raw file** and open it locally. The browser compares 6 synthetic scenarios evaluated by the [Python model](demo.py). Use **Inspect the sample input** to see the values behind each decision.

![At the close — 8 units](art/first.svg)

Step through second 60, the late arrival and its correction. The aggregate changes only when the new record has been received. Replaying an identical revision leaves volume alone.

![Late trade — 12 units](art/compare.svg)

| Scenario | Expected result |
| --- | --- |
| At the close | 8 units |
| Late trade | 12 units |
| Correction | 11 units |
| Retry | 11 units |
| Before receipt | 0 units |
| Shuffled feed | 11 units |

Times are integer seconds relative to one minute. Volumes are synthetic whole units. Correction identity and revision ordering are scoped to the selected venue.

**Look closer.** Reverse the order of the input list. Revision identity and arrival time should recover the same eligible trades at a fixed cutoff.

### Run locally

Use Python 3.11 or later in the extracted project directory. The examples use the standard library.

```sh
python demo.py
python -m unittest -v
```

<details>
<summary>Change the input and check the result</summary>

For a custom run, copy the following input into `trial.json`, change one value and run `python demo.py --input trial.json`. Keep the same field names and types.

```json
{
  "cutoff": 60,
  "trades": [
    [
      "North",
      "A",
      24,
      25,
      1,
      8
    ],
    [
      "South",
      "Z",
      20,
      21,
      1,
      19
    ],
    [
      "North",
      "B",
      58,
      63,
      1,
      4
    ],
    [
      "North",
      "B",
      58,
      66,
      2,
      3
    ],
    [
      "North",
      "B",
      58,
      68,
      2,
      3
    ],
    [
      "North",
      "C",
      60,
      61,
      1,
      20
    ]
  ]
}
```

[The tests](test_demo.py) check the expected outcomes in [cases.json](cases.json), repeat each evaluation and verify that the input stayed intact. The offline view contains the original examples and does not read your custom file.

</details>

---

CandleForge asks whether a minute exists. This study asks which version existed at a given time.

**Continue to [CandleForge](https://github.com/Quant-Grade/QG-CandleForge-)** · [All studies](https://github.com/Quant-Grade/Quant-Grade/blob/main/projects/README.md) · [RaveBear](https://github.com/Quant-Grade)
