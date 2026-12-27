# Data Collector

[Quant-Grade](https://github.com/Quant-Grade)  /  [Field guide](https://github.com/Quant-Grade/Quant-Grade/blob/main/projects/README.md)  /  Market microstructure

A trade happens at second 58. My collector hears about it at 63, after the minute closes. Should a replay at second 60 get those four units? Move the cutoff and watch the answer change.

[**Download the offline demo**](https://raw.githubusercontent.com/Quant-Grade/QG-Data-Collector/main/demo.html) · [Project ZIP](https://github.com/Quant-Grade/QG-Data-Collector/archive/refs/heads/main.zip) · [Engineering notes](https://github.com/Quant-Grade/Quant-Grade/blob/main/projects/cryptosystems.md)

## Rebuild the minute as it was known

The North feed has eight units at the close. The late trade adds four. Three seconds later a correction changes its size to three. Another copy of that revision leaves volume at eleven.

![North volume at seconds 60, 63, 66 and 68 is 8, 12, 11 and 11 units. The final retry changes nothing.](docs/decision.svg)

The [public replay](cases.json) uses a synthetic feed. CryptoSystems, the wider collection system, keeps raw exchange observations and rebuilds affected intervals. The live connections and operational records stay private.

Exchange time determines which minute owns a trade. Arrival time determines when a researcher could first have known about it. The system stores observations before building summaries. Preserving both clocks makes it possible to reconstruct the original view alongside a corrected one.

## What happens inside a closed minute

On a distinct arrival the microstructure collector saves the raw observation and marks the affected minute for recomputation together. Several closely spaced arrivals can be handled in one rebuild. The replacement uses the ordered observations still available for that minute. A count and a quality record accompany the new summary.

If a correction replaces the entire minute with three units, the other eight disappear. Adding the full revised trade again would count it twice. The collector needs the distinct observations behind the total.

<details>
<summary>Inspect the responsibilities</summary>

- **Collector** · Preserve event time, receipt time and the inputs used in a recomputation.
- **Market semantics** · Validate tick and contract units before calculating derived values. Keep age separate from completeness.
- **Sequence replay** · Use only material available at the decision cutoff and preserve the original sequence definition.

</details>

## Three systems a replay depends on

Collection owns the observations. Market Intel defines price increments, time windows and quality. The Sequence Workstation uses those inputs to evaluate an ordered path. A current correction can improve the reconstructed history while remaining unavailable to the original decision. That is why a timestamp for the corrected publication belongs beside the market timestamp.

## Replay a late trade

Save [demo.html](demo.html) with **Download raw file** and open it locally. Choose **Inspect the sample input** to compare the saved cases with the [Python exercise](demo.py).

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

Reverse the order of the input list. Revision identity and arrival time should recover the same eligible trades at a fixed cutoff.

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
