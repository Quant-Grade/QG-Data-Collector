# Data Collector

**[Quant-Grade](https://github.com/Quant-Grade) / RaveBear**   ·   Market data and research infrastructure

A trade happened at second 58 but reached the collector at second 63. Rebuilding the minute from today’s history gives a different answer from the one available at the close.

[**Download the offline demo**](https://raw.githubusercontent.com/Quant-Grade/QG-Data-Collector/main/demo.html) · [Project ZIP](https://github.com/Quant-Grade/QG-Data-Collector/archive/refs/heads/main.zip) · [Engineering notes](https://github.com/Quant-Grade/Quant-Grade/blob/main/projects/cryptosystems.md)

![At the close — 8 units](art/first.svg)

## Try the public edition

Save [demo.html](demo.html) with **Download raw file** and open it locally. The browser compares 6 synthetic scenarios evaluated by the [Python model](demo.py). Use **Inspect the sample input** to see the values behind each decision.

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

## Run it with your own inputs

Use Python 3.11 or later in the extracted project directory. The examples use the standard library.

```sh
python demo.py
python -m unittest -v
```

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

---

**Inside the wider project** · The following design notes cover the source project. Any historical results refer to those earlier builds.

## A correction has two clocks

Exchange time determines which minute owns a trade. Arrival time determines when a researcher could first have known about it. The system stores observations before building summaries. Preserving both clocks makes it possible to reconstruct the original view alongside a corrected one.

## What happens inside a closed minute

On a distinct arrival the microstructure collector saves the raw observation and marks the affected minute for recomputation together. Several closely spaced arrivals can be handled in one rebuild. The replacement uses the ordered observations still available for that minute. A count and a quality record accompany the new summary.

Take a minute with executions of two and three units. A one-unit trade arrives late. Writing a fresh one-unit aggregate loses five units. Adding one on every delivery introduces a different problem when the late message repeats. Rebuilding from distinct source observations gives six units in either delivery order.

| Component | What to check |
| --- | --- |
| **Collector** | Preserve event time, receipt time and the inputs used in a recomputation. |
| **Market semantics** | Validate tick and contract units before calculating derived values. Keep age separate from completeness. |
| **Sequence replay** | Use only material available at the decision cutoff and preserve the original sequence definition. |

## Three systems a replay depends on

Collection owns the observations. Market Intel defines price increments, time windows and quality. The Sequence Workstation uses those inputs to evaluate an ordered path. A current correction can improve the reconstructed history while remaining unavailable to the original decision. That is why a timestamp for the corrected publication belongs beside the market timestamp.
