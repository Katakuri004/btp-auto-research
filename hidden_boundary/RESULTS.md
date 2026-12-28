# Results: can AI find the wear boundary under a deposit?

29 December 2026. CNC turning, public ExtraDrey photographs, **simulated** deposits.

## The answer

**Not better than a straight line.** Where a deposit hid the boundary, the network was wrong by 20.1 µm on average. Drawing a straight line across the gap, using the same photograph, was wrong by 19.8 µm. The difference is −0.3 µm (95% interval −0.8 to +0.2 µm), so the network brings no useful gain. The rule set before the run needed at least +2 µm for success.

Two inserts that were kept out of all training and tuning say the same: 14.1 µm for the network and 14.2 µm for the straight line.

![Error per insert, network against straight line](../experiments/hidden-wear-boundary/runs/2026-12-29-01-simulated-deposits/error-per-insert.png)

## KPIs

Seven inserts, each tested by a model that never saw it: 128 photographs, 1,024 simulated cases, 136,243 hidden points. Every insert counts equally.

| KPI | Target | Result | Met? |
|---|---|---|---|
| Gain over a straight line from the same photograph | at least +2 µm | **−0.3 µm** (−0.8 to +0.2) | No |
| Error at hidden points | 15 µm or less | **20.1 µm** (16.4 to 23.4) | No. CT013 alone reaches 10.6 µm |
| Error in mean wear width | 15 µm or less | **8.8 µm** (6.7 to 10.5) | Yes, but the straight line also gives 8.7 µm |
| Bias in mean wear width | reported | −2.0 µm (−5.5 to +1.3), from −9.9 µm (CT006) to +5.4 µm (CT003) | |
| Truth inside the 90% band | 85% to 95% | **87%** (78% to 96% by insert) | Yes on average |
| "Cannot tell" points are worse | yes | 34 µm where it abstains, 19 µm where it answers. Clear on 6 of 7 inserts. On CT004 it abstained in only one photograph and there is no real difference | Yes |
| Share marked "cannot tell" | reported | 14% (1% to 52% by insert) | |
| Knows which points are hidden | reported | 99% correct | |
| Model against human readers | better than readers | **Not tested.** Needs real cleaned pairs and readers | |

| Training and speed | Measured |
|---|---|
| Model size | 16.9 million parameters |
| Training time | 6.2 min per fold, 51 min for all seven with start-up. Scoring took 8 min |
| Graphics memory | 2.6 GB |
| Training speed | about 85 pictures/s including start-up |
| Final training loss / calibration loss | 3.6 to 3.8 / 4.2 to 4.7 |
| Time per photograph | 0.19 s and 0.25 s in two measurements, mostly straightening on the CPU. The network takes 0.03 to 0.05 s |

![Training curves](../experiments/hidden-wear-boundary/runs/2026-12-29-01-simulated-deposits/training-curves.png)

## Where the error comes from

This run cannot say *why* the network brings no gain. There may be little to see beside a deposit, too few labelled inserts, or labels that are too rough. It does show the following.

1. **Reading the visible edge costs about 5 µm.** Even where nothing is hidden, the network differs from the human outline by 15 µm. A straight line that starts from the *true* visible boundary misses by 15.0 µm under the deposit, against 19.8 µm when it starts from the network's reading. This hurts the network and the straight line alike, so it explains the size of the error and not the missing gain.
2. **The human outlines limit what can be shown.** The same edges were outlined at two magnifications. The two outlines differ by 5.5 to 15.9 µm depending on the insert, about 10 µm on average.
3. **The network does not win at any deposit width.** It is level up to 300 µm and about 1 µm worse beyond that.

| Hidden width | Network | Straight line, same photograph | Straight line, true ends |
|---|---:|---:|---:|
| under 100 µm | 18.7 | 18.8 | 13.0 |
| 100 to 200 µm | 19.3 | 19.1 | 13.9 |
| 200 to 300 µm | 18.3 | 18.2 | 13.9 |
| over 300 µm | 23.4 | 22.5 | 18.6 |

Typical cases, one per insert, each with that insert's median error:

![Typical cases](../experiments/hidden-wear-boundary/runs/2026-12-29-01-simulated-deposits/examples.jpg)

## What this does and does not show

- The deposits are **simulated**: real metal texture pasted in made-up shapes. A real deposit may look different.
- The labels come with the dataset and show the border **visible in an uncleaned photograph**, not the boundary after cleaning. The dataset has a separate label for stuck material, used in 72 masks (CT011, CT012 and CT013). Those parts of the edge were left out of scoring: about 18% of the worn edge on CT012 and 4% on CT011 and CT013. The withheld-insert scores therefore skip the places with real deposits. In an earlier paper the same group counted stuck material as wear. Whether they did so here is unknown.
- That people drew these outlines is taken from that earlier paper. The label file of this release does not say how they were made.
- Only seven inserts were tested, plus two withheld ones. Four of the seven were seen during development.
- One training run per fold. Repeating with other random starts could shift the numbers slightly.

## What works and can be reused

- A pipeline from raw photograph to wear profile, scored on inserts absent from each model's training. Its mean-width error is 8.8 µm.
- A "cannot tell" signal that points to the worse cases on six of seven inserts.
- Wear outlines for nine inserts in ExtraDrey, and 72 masks that mark **real stuck material**. The project's earlier check had found no pixels of either kind in the archives it opened. They could make future simulated deposits more realistic.

## Recommendation

Stop tuning the hidden-part network. Use the straight line under deposits, and put the effort into (1) reading the visible boundary better and (2) a small set of **real** photographs before and after cleaning. Without those pairs, neither the original claim nor a comparison with human readers can be tested.

## Files

- [Step log](STEPS.md) · [formal report](../experiments/hidden-wear-boundary/runs/2026-12-29-01-simulated-deposits/REPORT.md) · [frozen plan](../experiments/hidden-wear-boundary/runs/2026-12-29-01-simulated-deposits/plan.json)
- Scores: [seven inserts](../experiments/hidden-wear-boundary/runs/2026-12-29-01-simulated-deposits/cv.json) · [withheld inserts](../experiments/hidden-wear-boundary/runs/2026-12-29-01-simulated-deposits/locked.json) · [every case](../experiments/hidden-wear-boundary/runs/2026-12-29-01-simulated-deposits/cv-cases.csv)

To repeat the run after fetching the photographs:

```powershell
.venv/Scripts/python hidden_boundary/build.py
```

```powershell
.venv/Scripts/python hidden_boundary/run.py --steps 2000 --out experiments/hidden-wear-boundary/runs/2026-12-29-01-simulated-deposits
```

Photographs, trained models and the raw predictions stay on the laptop in `data/public/extradrey-flank/` and are not on GitHub.
