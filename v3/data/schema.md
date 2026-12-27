# Common Data Representation Schema (`v3/data/schema.py`)

This schema standardizes heterogeneous public and future physical-experiment tool-wear datasets into one SI-unit representation **without erasing original dataset definitions, native units, or specimen-level grouping**.

## Design Principles

1. **Preserve Native Definitions & Units**: Every `WearMeasurement` stores `value_native`, `unit_native`, and `original_definition` alongside `value_si_m` (meters, `None` if export unit is unverified — e.g., Vicomtech's `Vb`).
2. **Prevent Specimen-Level Leakage**: Every observation, run, image, measurement, and annotation carries `tool_id` and `corner_id`. Split validation helpers (`validate_no_specimen_leakage`, `assert_no_specimen_leakage`) enforce disjoint physical specimens across train/validation/test splits.
3. **Explicit Outcome & Treatment States**: Aligns with the V3 metrology redesign:
   - `TreatmentState`: `unmodified_as_cut`, `cleaned_post_deposit_removal`, `etched_post_treatment`, `unused_control_baseline`, `unused_post_treatment`, `unknown`.
   - `OutcomeState` (7 states): `fully_measurable`, `partially_obscured`, `unreadable_boundary`, `registration_failure`, `incomplete_deposit_removal`, `treatment_damage`, `unresolved`.
4. **Control-Tier Explicitness**: `Corner.control_tier` distinguishes `tier1_worn_clean`, `tier2_worn_low_deposit`, `tier3_artificial`, `tier4_unused`, and `none` so unused inserts cannot silently enter primary wear-contrast estimation.
5. **Mask Meaning Explicitness**: `DepositAnnotation.mask_meaning` distinguishes `deposit_mask`, `wear_zone_mask`, `whole_tool_mask`, and `none` so whole-tool silhouettes (e.g., ELTE-TCM-46k) are never misread as deposit masks.

## Core Entities

| Entity | Primary Key | Key Foreign Keys | Purpose |
|---|---|---|---|
| `Dataset` | `dataset_id` | — | Source URL/DOI, version, licence, process, original wear definition, checksum summary |
| `PhysicalTool` | `tool_id` | `dataset_id` | Physical parent tool / insert holder unit (leakage group key) |
| `Insert` | `insert_id` | `tool_id`, `dataset_id` | ISO designation, corner count, edge preparation |
| `Corner` | `corner_id` | `insert_id`, `tool_id` | Individual cutting corner/edge, control status & tier |
| `MachiningRun` | `run_id` | `corner_id`, `tool_id` | Material, `v_c` (m/s), `f` (m/rev), `a_p` (m), coolant, elapsed time, duration, setup |
| `Observation` | `observation_id` | `run_id`, `corner_id`, `tool_id` | Inspection visit linking images, measurements, treatment & 7-state outcome |
| `ImageRecord` | `image_id` | `observation_id`, `corner_id`, `tool_id` | View type, px dims, channels, SHA-256, 64-bit dHash, calibration ID, mask flag |
| `Calibration` | `calibration_id` | `dataset_id` | Pixel size (`m/px`), magnification, instrument, standard uncertainty, verification status |
| `WearMeasurement` | `measurement_id` | `observation_id`, `corner_id`, `tool_id` | Native value/unit, SI value (`m`), uncertainty, method, interpolation flag |
| `DepositAnnotation` | `annotation_id` | `observation_id`, `corner_id`, `tool_id` | Presence, class, coverage fraction, boundary-intersection flag, explicit mask meaning |
| `RegistrationPair` | `pair_id` | `before_image_id`, `after_image_id` | Before/after image pairing, transform, landmark RMSE (m), verification status |
| `MeasurementStation` | `station_id` | `corner_id`, `dataset_id` | Station position along edge (m), local `VB` (m), 7-state outcome, occlusion flag |
| `UncertaintyComponent` | `component_id` | `dataset_id` | Type A/B, distribution, `u` (m), sensitivity coeff, correlation group |

## Unit Conversion Helpers

- `to_meters(value, unit)` — accepts `m`, `mm`, `um`, `µm`, `nm`.
- `to_micrometers(value, unit)` — returns µm via `to_meters`.
- `to_m_per_s(value, unit)` — accepts `m/s`, `m/min`, `mm/min`.

Unknown units raise `ValueError`. Unverified export units must remain `value_si_m=None` rather than guessing.

## Adapters Included

- `load_extradrey_workbook_bundle(xlsx_path)` — ExtraDrey v1.0 turning cohort (`Experiment_Documentation.xlsx`).
- `load_zenodo_19239341_bundle(csv_path)` — Zenodo 19239341/19239342 turning flank-wear microscope dataset.
- `load_vicomtech_bundle(csv_path)` — Vicomtech turning wear CSV (preserves `Vb` as native/unverified SI unit and marks `is_interpolated=True`).
