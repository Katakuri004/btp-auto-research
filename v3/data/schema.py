"""Common SI-unit data representation schema for tool-wear & deposit metrology datasets.

Defines canonical dataclasses preserving original dataset definitions, provenance,
unit conversions, and specimen-level grouping keys to prevent train/test leakage.
"""

from __future__ import annotations

import csv
import json
from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import Any, Literal, Optional

# --- SI Conversion Helpers (explicit, lossless float64) ---
UNIT_TO_METERS: dict[str, float] = {
    "m": 1.0,
    "mm": 1e-3,
    "um": 1e-6,
    "µm": 1e-6,
    "nm": 1e-9,
}

UNIT_TO_M_PER_S: dict[str, float] = {
    "m/s": 1.0,
    "m/min": 1.0 / 60.0,
    "mm/min": 1e-3 / 60.0,
}


def to_meters(value: float, unit: str) -> float:
    if unit not in UNIT_TO_METERS:
        raise ValueError(f"Unsupported length unit: {unit!r}")
    return float(value) * UNIT_TO_METERS[unit]


def to_micrometers(value: float, unit: str) -> float:
    return to_meters(value, unit) * 1e6


def to_m_per_s(value: float, unit: str) -> float:
    if unit not in UNIT_TO_M_PER_S:
        raise ValueError(f"Unsupported speed unit: {unit!r}")
    return float(value) * UNIT_TO_M_PER_S[unit]


TreatmentState = Literal[
    "unmodified_as_cut",
    "cleaned_post_deposit_removal",
    "etched_post_treatment",
    "unused_control_baseline",
    "unused_post_treatment",
    "unknown",
]

OutcomeState = Literal[
    "fully_measurable",
    "partially_obscured",
    "unreadable_boundary",
    "registration_failure",
    "incomplete_deposit_removal",
    "treatment_damage",
    "unresolved",
]


@dataclass
class Dataset:
    dataset_id: str
    source_url: str
    version: str
    licence: str
    process: str  # turning | milling | drilling | mixed
    original_wear_definition: str
    native_wear_unit: str
    checksum_summary: str = ""
    notes: str = ""


@dataclass
class PhysicalTool:
    tool_id: str
    dataset_id: str
    tool_family: str
    substrate: str = "unknown"
    coating: str = "unknown"
    batch_id: str = "unknown"
    manufacturer_code: str = "unknown"


@dataclass
class Insert:
    insert_id: str
    tool_id: str
    dataset_id: str
    iso_designation: str = "unknown"
    corner_count: Optional[int] = None
    edge_preparation: str = "unknown"


@dataclass
class Corner:
    corner_id: str
    insert_id: str
    tool_id: str  # specimen-level leakage group key!
    dataset_id: str
    corner_index: str = "1"
    is_control: bool = False
    control_tier: str = "none"  # none | tier1_worn_clean | tier2_worn_low_deposit | tier3_artificial | tier4_unused


@dataclass
class MachiningRun:
    run_id: str
    dataset_id: str
    corner_id: str
    tool_id: str
    process: str
    workpiece_material: str = "unknown"
    cutting_speed_m_per_s: Optional[float] = None
    feed_m_per_rev: Optional[float] = None
    depth_of_cut_m: Optional[float] = None
    coolant: str = "unknown"
    elapsed_time_s: Optional[float] = None
    duration_s: Optional[float] = None
    setup_id: str = "unknown"


@dataclass
class Calibration:
    calibration_id: str
    dataset_id: str
    status: str  # verified_scale | nominal_only | uncalibrated | unknown
    pixel_size_x_m: Optional[float] = None
    pixel_size_y_m: Optional[float] = None
    magnification: Optional[float] = None
    instrument: str = "unknown"
    standard_uncertainty_m: Optional[float] = None
    notes: str = ""


@dataclass
class ImageRecord:
    image_id: str
    dataset_id: str
    observation_id: str
    tool_id: str
    corner_id: str
    relative_path: str
    view_type: str  # flank | rake | cutting_edge | top | heightmap | mask | unknown
    width_px: Optional[int] = None
    height_px: Optional[int] = None
    channels: Optional[int] = None
    sha256: str = ""
    dhash: str = ""
    calibration_id: Optional[str] = None
    magnification: Optional[float] = None
    is_mask: bool = False


@dataclass
class WearMeasurement:
    measurement_id: str
    dataset_id: str
    observation_id: str
    corner_id: str
    tool_id: str
    metric_name: str  # VB_B | VB_Bmax | VB_max | VB_area | VB_perimeter | Vb_native
    value_native: float
    unit_native: str
    value_si_m: Optional[float] = None
    standard_uncertainty_m: Optional[float] = None
    method: str = "unknown"
    is_interpolated: Optional[bool] = None
    original_definition: str = ""


@dataclass
class DepositAnnotation:
    annotation_id: str
    dataset_id: str
    observation_id: str
    corner_id: str
    tool_id: str
    has_deposit: Optional[bool] = None
    deposit_class: str = "unknown"  # none | low | heavy | bue | bul | unknown
    coverage_fraction: Optional[float] = None
    intersects_wear_boundary: Optional[bool] = None
    mask_path: Optional[str] = None
    mask_meaning: str = "unknown"  # deposit_mask | wear_zone_mask | whole_tool_mask | none


@dataclass
class RegistrationPair:
    pair_id: str
    dataset_id: str
    tool_id: str
    corner_id: str
    before_image_id: str
    after_image_id: str
    registration_method: str = "unknown"
    status: str = "unverified"  # verified | failed | not_applicable | unverified
    landmark_rmse_m: Optional[float] = None
    transform_type: str = "unknown"


@dataclass
class MeasurementStation:
    station_id: str
    dataset_id: str
    corner_id: str
    position_along_edge_m: Optional[float] = None
    local_vb_m: Optional[float] = None
    outcome_state: OutcomeState = "unresolved"
    obscured_by_deposit: Optional[bool] = None


@dataclass
class UncertaintyComponent:
    component_id: str
    dataset_id: str
    name: str
    category: Literal["Type_A", "Type_B"]
    distribution: str  # normal | rectangular | triangular | t
    standard_uncertainty_m: float
    sensitivity_coeff: float = 1.0
    correlation_group: str = "independent"
    notes: str = ""


@dataclass
class Observation:
    observation_id: str
    dataset_id: str
    run_id: str
    corner_id: str
    tool_id: str
    treatment_state: TreatmentState = "unknown"
    outcome_state: OutcomeState = "unresolved"
    timestamp_s: Optional[float] = None
    timestamp_convention: str = "unknown"  # start | end | discrete | unknown
    image_ids: list[str] = field(default_factory=list)
    wear_measurement_ids: list[str] = field(default_factory=list)
    deposit_annotation_ids: list[str] = field(default_factory=list)
    extra: dict[str, Any] = field(default_factory=dict)


@dataclass
class UnifiedDatasetBundle:
    dataset: Dataset
    tools: list[PhysicalTool] = field(default_factory=list)
    inserts: list[Insert] = field(default_factory=list)
    corners: list[Corner] = field(default_factory=list)
    runs: list[MachiningRun] = field(default_factory=list)
    observations: list[Observation] = field(default_factory=list)
    images: list[ImageRecord] = field(default_factory=list)
    calibrations: list[Calibration] = field(default_factory=list)
    wear_measurements: list[WearMeasurement] = field(default_factory=list)
    deposit_annotations: list[DepositAnnotation] = field(default_factory=list)
    registration_pairs: list[RegistrationPair] = field(default_factory=list)
    stations: list[MeasurementStation] = field(default_factory=list)
    uncertainty_components: list[UncertaintyComponent] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)

    def save_json(self, path: Path) -> None:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(self.to_dict(), indent=2), encoding="utf-8")


def validate_no_specimen_leakage(
    train_records: list[dict[str, Any]],
    val_records: list[dict[str, Any]],
    test_records: list[dict[str, Any]] | None = None,
    group_key: str = "tool_id",
) -> tuple[bool, dict[str, list[str]]]:
    """Ensure zero overlap of physical specimen IDs across splits.

    Returns (is_clean, overlaps_dict).
    """
    def _groups(recs: list[dict[str, Any]]) -> set[str]:
        return {str(r[group_key]) for r in recs if group_key in r and r[group_key] is not None}

    tr = _groups(train_records)
    va = _groups(val_records)
    te = _groups(test_records or [])

    overlaps = {
        "train_val": sorted(tr & va),
        "train_test": sorted(tr & te),
        "val_test": sorted(va & te),
    }
    is_clean = not any(overlaps.values())
    return is_clean, overlaps


def assert_no_specimen_leakage(
    train_records: list[dict[str, Any]],
    val_records: list[dict[str, Any]],
    test_records: list[dict[str, Any]] | None = None,
    group_key: str = "tool_id",
) -> None:
    ok, overlaps = validate_no_specimen_leakage(train_records, val_records, test_records, group_key=group_key)
    if not ok:
        raise ValueError(f"Specimen-level leakage detected on {group_key!r}: {overlaps}")


# --- Lightweight Dataset Adapters ---

def load_vicomtech_bundle(csv_path: Path) -> UnifiedDatasetBundle:
    """Adapt Vicomtech dataset-machine-tool-wear CSV into the unified schema.

    Preserves native Vb values because physical export unit is unconfirmed in the release.
    """
    ds = Dataset(
        dataset_id="vicomtech-wear",
        source_url="https://github.com/Vicomtech/dataset-machine-tool-wear",
        version="commit fa7941101847541cdd31339d6481ee61d152d80f",
        licence="CC BY-SA 4.0",
        process="turning",
        original_wear_definition="Flank wear label 'Vb' (native export unit unconfirmed; parent paper describes linear interpolation between optical measurements).",
        native_wear_unit="unknown_native_Vb",
    )
    bundle = UnifiedDatasetBundle(dataset=ds)
    seen_tools: set[str] = set()
    with csv_path.open("r", encoding="utf-8-sig", newline="") as fh:
        reader = csv.DictReader(fh)
        for idx, row in enumerate(reader):
            raw_tool = row.get("ToolID") or row.get("tool_id") or row.get("tool") or row.get("id") or "unknown"
            tool_id = f"vicomtech_T{raw_tool}"
            corner_id = f"{tool_id}_C1"
            if tool_id not in seen_tools:
                seen_tools.add(tool_id)
                bundle.tools.append(PhysicalTool(tool_id=tool_id, dataset_id=ds.dataset_id, tool_family="turning_insert"))
                bundle.inserts.append(Insert(insert_id=f"{tool_id}_INS", tool_id=tool_id, dataset_id=ds.dataset_id))
                bundle.corners.append(Corner(corner_id=corner_id, insert_id=f"{tool_id}_INS", tool_id=tool_id, dataset_id=ds.dataset_id))
            run_id = f"{tool_id}_R{idx}"
            obs_id = f"{tool_id}_O{idx}"
            vb_str = row.get("Vb") or row.get("vb") or row.get("VB")
            vb_val = float(vb_str) if vb_str not in (None, "") else float("nan")
            bundle.runs.append(MachiningRun(run_id=run_id, dataset_id=ds.dataset_id, corner_id=corner_id, tool_id=tool_id, process="turning"))
            bundle.observations.append(Observation(
                observation_id=obs_id,
                dataset_id=ds.dataset_id,
                run_id=run_id,
                corner_id=corner_id,
                tool_id=tool_id,
                treatment_state="unmodified_as_cut",
                outcome_state="unresolved",
                wear_measurement_ids=[f"{obs_id}_W"],
            ))
            bundle.wear_measurements.append(WearMeasurement(
                measurement_id=f"{obs_id}_W",
                dataset_id=ds.dataset_id,
                observation_id=obs_id,
                corner_id=corner_id,
                tool_id=tool_id,
                metric_name="Vb_native",
                value_native=vb_val,
                unit_native="unknown_native_Vb",
                value_si_m=None,  # Deliberately preserved as None until export unit is verified!
                method="interpolated_from_optical_parent_paper",
                is_interpolated=True,
                original_definition=ds.original_wear_definition,
            ))
    return bundle


def load_extradrey_workbook_bundle(xlsx_path: Path) -> UnifiedDatasetBundle:
    """Adapt ExtraDrey Experiment_Documentation.xlsx into the unified schema."""
    import openpyxl

    ds = Dataset(
        dataset_id="extradrey-v1",
        source_url="https://doi.org/10.15480/882.17237",
        version="v1.0 (2026-06-02)",
        licence="CC0 / Public Domain Mark 1.0",
        process="turning",
        original_wear_definition="VB_Max in µm produced by a machine-vision program on offline flank images.",
        native_wear_unit="um",
    )
    bundle = UnifiedDatasetBundle(dataset=ds)
    wb = openpyxl.load_workbook(xlsx_path, read_only=True, data_only=True)
    ws = wb.active
    rows = list(ws.iter_rows(values_only=True))
    wb.close()

    # Locate header row containing experiment ID / VB_Max
    header_idx = 0
    for i, r in enumerate(rows[:10]):
        joined = " ".join(str(x) for x in r if x is not None)
        if "ES" in joined or "VB" in joined or "Tool" in joined or "ID" in joined:
            if any(str(x or "").strip().lower().startswith("exp") for x in r) or "VB" in joined:
                header_idx = i
                break

    seen_tools: set[str] = set()
    seen_edges: set[str] = set()
    for r in rows[header_idx + 1:]:
        if not r or not r[0] or not str(r[0]).startswith("ES"):
            continue
        exp_id = str(r[0]).strip()
        setup_id = str(r[5]).strip() if len(r) > 5 and r[5] is not None else "unknown"
        material = str(r[6]).strip() if len(r) > 6 and r[6] is not None else "unknown"
        geom = str(r[10]).strip() if len(r) > 10 and r[10] is not None else "unknown"
        batch = str(r[11]).strip() if len(r) > 11 and r[11] is not None else "unknown"
        parent_tool = str(r[12]).strip() if len(r) > 12 and r[12] is not None else "unknown"
        edge_id = str(r[13]).strip() if len(r) > 13 and r[13] is not None else f"{parent_tool}_1"
        t_start = float(r[16]) if len(r) > 16 and isinstance(r[16], (int, float)) else None
        t_end = float(r[17]) if len(r) > 17 and isinstance(r[17], (int, float)) else None
        ap_mm = float(r[18]) if len(r) > 18 and isinstance(r[18], (int, float)) else None
        vc_m_min = float(r[19]) if len(r) > 19 and isinstance(r[19], (int, float)) else None
        f_mm_rev = float(r[20]) if len(r) > 20 and isinstance(r[20], (int, float)) else None
        dur_s = float(r[23]) if len(r) > 23 and isinstance(r[23], (int, float)) else None
        vb_um = r[32] if len(r) > 32 else None

        if parent_tool not in seen_tools:
            seen_tools.add(parent_tool)
            bundle.tools.append(PhysicalTool(
                tool_id=parent_tool, dataset_id=ds.dataset_id, tool_family="turning_insert", batch_id=batch
            ))
            bundle.inserts.append(Insert(
                insert_id=f"{parent_tool}_INS", tool_id=parent_tool, dataset_id=ds.dataset_id, iso_designation=geom
            ))
        if edge_id not in seen_edges:
            seen_edges.add(edge_id)
            bundle.corners.append(Corner(
                corner_id=edge_id, insert_id=f"{parent_tool}_INS", tool_id=parent_tool, dataset_id=ds.dataset_id, corner_index=edge_id.split("_")[-1]
            ))
        bundle.runs.append(MachiningRun(
            run_id=exp_id,
            dataset_id=ds.dataset_id,
            corner_id=edge_id,
            tool_id=parent_tool,
            process="turning",
            workpiece_material=material,
            cutting_speed_m_per_s=to_m_per_s(vc_m_min, "m/min") if vc_m_min is not None else None,
            feed_m_per_rev=to_meters(f_mm_rev, "mm") if f_mm_rev is not None else None,
            depth_of_cut_m=to_meters(ap_mm, "mm") if ap_mm is not None else None,
            elapsed_time_s=t_end,
            duration_s=dur_s,
            setup_id=setup_id,
        ))
        w_ids = []
        if isinstance(vb_um, (int, float)) and vb_um > 0:
            wid = f"{exp_id}_VBmax"
            w_ids.append(wid)
            bundle.wear_measurements.append(WearMeasurement(
                measurement_id=wid,
                dataset_id=ds.dataset_id,
                observation_id=exp_id,
                corner_id=edge_id,
                tool_id=parent_tool,
                metric_name="VB_max",
                value_native=float(vb_um),
                unit_native="um",
                value_si_m=to_meters(float(vb_um), "um"),
                method="machine_vision_program",
                is_interpolated=False,
                original_definition=ds.original_wear_definition,
            ))
        bundle.observations.append(Observation(
            observation_id=exp_id,
            dataset_id=ds.dataset_id,
            run_id=exp_id,
            corner_id=edge_id,
            tool_id=parent_tool,
            treatment_state="unmodified_as_cut",
            outcome_state="unresolved",
            timestamp_s=t_end,
            timestamp_convention="end",
            wear_measurement_ids=w_ids,
            extra={"t_start_s": t_start, "accel_flag": r[28] if len(r) > 28 else None, "img_flag": r[31] if len(r) > 31 else None},
        ))
    return bundle


def load_zenodo_19239341_bundle(csv_path: Path) -> UnifiedDatasetBundle:
    """Adapt Zenodo 19239341/19239342 Measurements_and_classification.csv into the unified schema."""
    ds = Dataset(
        dataset_id="zenodo-19239341",
        source_url="https://doi.org/10.5281/zenodo.19239342",
        version="record-19239342 (concept 19239341)",
        licence="CC BY 4.0",
        process="turning",
        original_wear_definition="Quantitative flank wear VBmax, wear area, wear perimeter, and expert usability classification.",
        native_wear_unit="see_csv_header",
    )
    bundle = UnifiedDatasetBundle(dataset=ds)
    import io, re
    raw = csv_path.read_text(encoding="utf-8-sig", errors="replace")
    first_line = raw.splitlines()[0] if raw else ""
    delim = ";" if first_line.count(";") > first_line.count(",") else ","
    reader = csv.DictReader(io.StringIO(raw, newline=""), delimiter=delim)
    seen_tools: set[str] = set()
    for idx, row in enumerate(reader):
        keys = list(row.keys())
        tid = str(row.get(keys[0], idx)).strip()
        m_prefix = re.match(r"(\d+)", tid)
        insert_prefix = m_prefix.group(1) if m_prefix else tid
        tool_id = f"z19239341_INS{insert_prefix}"
        corner_id = f"z19239341_{tid}"
        if tool_id not in seen_tools:
            seen_tools.add(tool_id)
            bundle.tools.append(PhysicalTool(tool_id=tool_id, dataset_id=ds.dataset_id, tool_family="turning_insert"))
            bundle.inserts.append(Insert(insert_id=tool_id, tool_id=tool_id, dataset_id=ds.dataset_id, iso_designation="CNMG 120404 NGZ", corner_count=4))
        bundle.corners.append(Corner(corner_id=corner_id, insert_id=tool_id, tool_id=tool_id, dataset_id=ds.dataset_id, corner_index=tid[len(insert_prefix):] or "1"))
        obs_id = f"{corner_id}_O1"
        bundle.runs.append(MachiningRun(run_id=f"{corner_id}_R1", dataset_id=ds.dataset_id, corner_id=corner_id, tool_id=tool_id, process="turning"))
        w_ids = []
        for k, v in row.items():
            if not k or v is None:
                continue
            kl = k.lower()
            if "vb" in kl:
                try:
                    val = float(str(v).replace(",", ".").strip())
                except ValueError:
                    continue
                unit = "mm" if "mm" in kl else ("um" if ("um" in kl or "µm" in kl) else "unknown")
                wid = f"{obs_id}_VB"
                w_ids.append(wid)
                bundle.wear_measurements.append(WearMeasurement(
                    measurement_id=wid,
                    dataset_id=ds.dataset_id,
                    observation_id=obs_id,
                    corner_id=corner_id,
                    tool_id=tool_id,
                    metric_name="VB_max",
                    value_native=val,
                    unit_native=unit,
                    value_si_m=to_meters(val, unit) if unit in UNIT_TO_METERS else None,
                    method="quantitative_microscopy",
                    is_interpolated=False,
                    original_definition=f"CSV column {k!r}",
                ))
        bundle.observations.append(Observation(
            observation_id=obs_id,
            dataset_id=ds.dataset_id,
            run_id=f"{corner_id}_R1",
            corner_id=corner_id,
            tool_id=tool_id,
            treatment_state="unmodified_as_cut",
            outcome_state="fully_measurable" if w_ids else "unresolved",
            wear_measurement_ids=w_ids,
            extra={k: v for k, v in row.items()},
        ))
    return bundle
