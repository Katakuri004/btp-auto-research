# debarrena2023brnn

- **Full reference:** Telmo Fernández De Barrena et al. (2023), *Tool remaining useful life prediction using bidirectional recurrent neural networks (BRNN)*, The International Journal of Advanced Manufacturing Technology. [University full text](https://ebiltegia.mondragon.edu/handle/20.500.11984/6024) · [DOI](https://doi.org/10.1007/s00170-023-10811-9)
- **Access:** FULLTEXT, publicly archived paper, §§2.1.2–2.1.4, 3.2 and Table 3. Accompanying public [repository](https://github.com/Vicomtech/dataset-machine-tool-wear/tree/fa7941101847541cdd31339d6481ee61d152d80f), README, CSV header, tool groups and licence examined.
- **Process and type:** CNC turning, RUL benchmark and associated data release.

## Setup and data

- The paper tracks tool wear via Alicona InfiniteFocus microscopy and linearly interpolates VB between inspections (§3.2, C14). Its prediction target is time remaining to a stated wear threshold (§2.1.3).
- The linked GitHub feature CSV has 2,054 rows across 13 distinct values of `tool` and a `Vb` field (C11). Licence in repository: CC BY-SA 4.0. The CSV header has no explicit time, pass or run ID. The release and the paper's split counts differ. Confirm row ordering, condition mappings, units and inspection flags before using it for chronological validation.

## Method and evaluation

- Recursive feature elimination and comparison of bidirectional and unidirectional recurrent models alongside simpler models. The paper reports an outer train/test split of eight versus four tools (§2.1.3, C10).
- **Leakage risk:** Outer split uses tool identity. The text describes selecting input variables before a split. Fold isolation of every selection step is UNKNOWN. Keep stage/label interpolation visible in any benchmark.

## Assessment

Use the CSV for a reproducible tool-disjoint split. A cutting-time baseline depends on independently verified chronology. Directly measured optical checkpoints deserve separate scoring from interpolated values when those flags can be recovered.
