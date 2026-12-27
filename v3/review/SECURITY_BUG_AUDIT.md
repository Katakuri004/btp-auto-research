# Wave 5 Track B — Final Security & Bug Hunter Audit (`0f1c25c..HEAD`)

**Target commit:** `4760089` (`feat/v3-metrology-overhaul`)  
**Diff range:** `0f1c25c..HEAD`  
**Audit scope:** Read-only static security audit, mathematical/correctness audit, cross-artifact consistency check, and targeted Python reproducers across `v3/`, `docs/bachelors-proposal-v3/`, `refs/library.bib`, and `.gitignore`.  
**No production files were modified during this audit.**

---

## Executive Summary

| Severity | Count | Summary |
| :--- | :---: | :--- |
| **CRITICAL** | 0 | No RCE, command injection, secret leakage, pickle/eval/exec, XSS, or tracked raw datasets found. |
| **HIGH** | 1 | `SafeCleaningRuleWrapper.evaluate()` fails open to `cleaning_not_indicated_validated` (or crashes uncaught) on negative/out-of-range/contradictory/malformed inputs when `model_validated=True`. |
| **MEDIUM** | 5 | `acquire.py` unverified `git_commit` overwrite + path-traversal/unbounded download/redirect risks; `audit.py` & vision loaders unbounded archive reads; `missingness.py` miscalibrated MAR rate & bias applied to MCAR/MAR; `tolerance_sensitivity.py` hardcoded V2 GUM constants (`10.13 / 11.66 / 21.76 µm`). |
| **LOW** | 9 | `deposit_recognition.py` unmasked background dilution of glare/specular features & unchecked `extractfile`/`imdecode`; `segmentation.py` dead 18-specimen build & scan-order boundary subsampling; `measurement_engine.py` `side` arg ignored; `schema.py` workbook close / duplicate `measurement_id`; `gum_budget.py` copula approximation & param naming; `label_uncertainty.py` NaN guard; `sample_size.py` / `control_gate.py` input-domain guards; `build_html_pdf.py` URL scheme filter & hardcoded Chrome path; `verify_artifacts.py` coverage gaps (`docs/`). |
| **INFO** | 5 | Hardcoded `/Users/ashish/...` paths across 21 files (89 hits, portability/privacy); `README.md` (unstaged) links to `v3/review/FINAL_DECISION_MEMO.md` (not yet present); `e04_registration/common.py` misleading ECC comment; `morphology_sensitivity.py` misleading paired-magnitude comment; `run_all_tests.sh` parser skips `error` counts (exit code still fails safely). |

---

## Clean / Verified-Safe Checks

- **Secrets & credentials:** `git grep` across `v3/`, `docs/bachelors-proposal-v3/`, and `refs/` found **0** API keys, PATs, JWTs, or private key blocks.
- **Git hygiene:** `git ls-files` contains **0** tracked files under `data/public/`, no `.env`, `.pem`, `.key`, `.pyc`, `__pycache__`, `.pytest_cache`, or `.DS_Store`. Largest tracked file is the intentional proposal PDF (`6.62 MB`).
- **Command injection / subprocess:** Zero `shell=True`, `os.system`, or `os.popen`. All `subprocess.run` / `check_output` calls pass explicit argv lists (`build.py` uses `pdflatex -no-shell-escape`).
- **Unsafe deserialization / code execution:** Zero `eval`, `exec`, `pickle`, `yaml.load`, or `torch.load`.
- **HTML / SVG / XSS:** `docs/bachelors-proposal-v3/proposal_v3.html` has **0** `<script>`, **0** inline `on*=` handlers, **0** `javascript:` URLs, **0** `file://` links, and **25/25** image assets present on disk. All 3 embedded SVGs are free of `<script>`, `<foreignObject>`, inline handlers, and `javascript:`.
- **LaTeX integrity:** `docs/bachelors-proposal-v3/` has `41` bib keys (0 duplicates, 0 non-HTTP URLs), `29` labels, `26` refs (**0 missing**), `81` cites (**0 missing**), `20` images (**0 missing**). Bare `_` / `&` hits occur solely inside math mode, macros, or `\begin{verbatim}` (`sections/08-appendices.tex:32-44`).
- **Bib fix verified:** `refs/library.bib:870` updated `16085` → `16092` (`ISO 8688-2:1989`); **0** active `16085` URLs remain in `refs/` or `docs/bachelors-proposal-v3/`.
- **Artifact verifier:** `.venv/bin/python v3/verify_artifacts.py` returned **`RESULT: PASS` (`0` warnings, `0` errors)** across 28 JSONs, 110 manifest paths, 126 links, issue tracker parity, dataset registry parity, and 100 secret-scanned files.
- **False-positive avoided:** `LogisticRegression(alpha=...)` in `v3/experiments/e13_cleaning_rule/cleaning_rule_e13.py` is **valid** in the active environment (`scikit-learn 1.10.0` exposes `alpha` in `LogisticRegression.__init__`).
- **Core statistical/metrological parity:** Spot-checked headline values in `docs/bachelors-proposal-v3/sections/04-preliminary.tex`, `06-stats-gum-sizing.tex`, and `proposal_v3.html` against E01, E02, E03, E04, E05, E06, E09, E11, E13, and E14 JSONs — all matched (aside from the E11 V2-vs-V3 GUM constant discrepancy noted in `MEDIUM-5`).
- **Data leakage:** E09/E13/E14 enforce tool/insert grouping; `Dataset_Machine_tool_wear.csv` has 154 columns and no row-index/timestamp leakage column (`CON.A.SREAL.S` has `0` NaNs; only `CV3.X_SK` and `CV3.X_KURT` have 571 NaNs, imputed inside train folds).

---

## Findings

### HIGH

#### HIGH-1: `SafeCleaningRuleWrapper.evaluate()` fails open (or crashes) on invalid, negative, contradictory, or malformed inputs
- **Location:** `v3/experiments/e13_cleaning_rule/cleaning_rule_e13.py:884-960` (and `__init__` bounds)
- **Context / Nuance:** Default instantiation uses `model_validated=False`, which blocks State 2 (`cleaning_not_indicated_validated`) in exploratory runs (`0/1200` skips verified in `e13_cleaning_rule.json`). However, whenever `model_validated=True` (the contract tested by `run_wrapper_safety_audit`), the docstring promises *"EVERY failure, NaN, Inf, exception, OOD flag, or uncertainty routes to a conservative state — NEVER to `cleaning_not_indicated_validated`"*, and the implementation violates this contract on multiple inputs.
- **Verified Reproducer (executed against `.venv/bin/python`, `model_validated=True`, dummy `p=0.01` model):**
  - `deposit_area_fraction = -5.0` → **`cleaning_not_indicated_validated` (`skip=True`)**
  - `deposit_area_fraction = 5.0` (> 1.0) → **`cleaning_not_indicated_validated` (`skip=True`)**
  - `boundary_intersection_length_um = -100.0` → **`cleaning_not_indicated_validated` (`skip=True`)** (bypasses `contact_len > 0.0`)
  - `touches_boundary = 1.0` with `boundary_intersection_length_um = 0.0` → **`cleaning_not_indicated_validated` (`skip=True`)**
  - `n_obscured_stations = 5.0` with `boundary_intersection_length_um = 0.0` → **`cleaning_not_indicated_validated` (`skip=True`)**
  - `min_dist_to_qj_clipped_um = 0.0` with `boundary_intersection_length_um = 0.0` → **`cleaning_not_indicated_validated` (`skip=True`)**
  - `mean_opacity = -2.0` / `min_dist_to_qj_clipped_um = -50.0` → **`cleaning_not_indicated_validated` (`skip=True`)**
  - `deposit_area_fraction = False`, `touches_boundary = False` (`bool` accepted by `float()`) → **`cleaning_not_indicated_validated` (`skip=True`)**
  - `manifest_ok = "false"`, `dual_grader_agree = "no"` (truthy non-`bool` strings) → **`cleaning_not_indicated_validated` (`skip=True`)**
  - `n_readable_stations = 12` (> 11) → **`cleaning_not_indicated_validated` (`skip=True`)**
  - `w_obs_um = 200.0` while `features["w_obs_uncleaned_um"] = 296.0` (conflicting value inside ±12 µm of 300 µm) → **`cleaning_not_indicated_validated` (`skip=True`)**
  - `w_obs_um = np.complex128(200+1j)` (silently truncated via `ComplexWarning`) → **`cleaning_not_indicated_validated` (`skip=True`)**
  - Constructor `p_skip_max = nan, u_single_um = nan` at `w_obs_um = 299.0` → **`cleaning_not_indicated_validated` (`skip=True`)** (`>` / `<=` against `NaN` return `False`)
  - `features = ["bad"]` → **uncaught `AttributeError`**
  - Custom `feature_names` omitting `boundary_intersection_length_um` with `features["boundary_intersection_length_um"] = "bad"` → **uncaught `ValueError`**
- **Impact:** Under a future validated deployment or misconfigured caller/upstream extractor, corrupted negative/out-of-range measurements, contradictory boundary flags, truthy string flags, or `NaN` thresholds can permit skipping required insert cleaning (asymmetric FN safety hazard).
- **Minimal Patch:**
```python
# In SafeCleaningRuleWrapper.__init__: validate finite, ordered thresholds
if not (
    all(math.isfinite(x) for x in (self.min_w_um, self.max_w_um, self.u_single_um, self.p_skip_max, self.p_clean_min))
    and 0.0 <= self.min_w_um < self.max_w_um
    and self.u_single_um >= 0.0
    and 0.0 <= self.p_skip_max < self.p_clean_min <= 1.0
):
    raise ValueError("Invalid SafeCleaningRuleWrapper thresholds")

# In SafeCleaningRuleWrapper.evaluate:
if not isinstance(ctx.features, dict):
    return self._result(RULE_STATE_TECH_FAIL, "malformed_features_mapping")
for name, flag in (("manifest", ctx.manifest_ok), ("calibration", ctx.calibration_ok),
                   ("focus", ctx.focus_ok), ("datum", ctx.datum_ok),
                   ("removal_protocol", ctx.removal_protocol_ok)):
    if flag is not True:
        return self._result(RULE_STATE_TECH_FAIL, f"technical_gate_failed:{name}")

# Reject bool and complex values; parse features strictly
FEATURE_BOUNDS = {
    "deposit_area_fraction": (0.0, 1.0),
    "boundary_intersection_length_um": (0.0, 1e5),
    "n_obscured_stations": (0.0, 11.0),
    "dist_from_cutting_edge_clipped_um": (0.0, 1e4),
    "min_dist_to_qj_clipped_um": (0.0, 1e4),
    "log_deposit_aspect_ratio": (0.0, 20.0),
    "touches_boundary": (0.0, 1.0),
    "mean_opacity": (0.0, 1.0),
    "w_obs_uncleaned_um": (0.0, 1e4),
}
for fn in self.feature_names:
    val = ctx.features.get(fn)
    if isinstance(val, (bool, complex, np.complexfloating)) or val is None or isinstance(val, str):
        return self._result(RULE_STATE_TECH_FAIL, f"invalid_type_feature:{fn}")
    try:
        fval = float(val)
    except (TypeError, ValueError):
        return self._result(RULE_STATE_TECH_FAIL, f"non_numeric_feature:{fn}")
    if not math.isfinite(fval):
        return self._result(RULE_STATE_TECH_FAIL, f"non_finite_feature:{fn}")
    lo, hi = FEATURE_BOUNDS.get(fn, (-math.inf, math.inf))
    if not (lo <= fval <= hi):
        return self._result(RULE_STATE_TECH_FAIL, f"out_of_range_feature:{fn}")

# Validate w_obs (and cross-check conflict with features['w_obs_uncleaned_um'])
w_feat = ctx.features.get("w_obs_uncleaned_um")
if ctx.w_obs_um is not None:
    if isinstance(ctx.w_obs_um, (bool, complex, np.complexfloating)):
        return self._result(RULE_STATE_TECH_FAIL, "invalid_w_obs")
    w_obs_f = float(ctx.w_obs_um)
    if not math.isfinite(w_obs_f):
        return self._result(RULE_STATE_TECH_FAIL, "invalid_w_obs")
    if w_feat is not None and abs(w_obs_f - float(w_feat)) > 1e-6:
        return self._result(RULE_STATE_TECH_FAIL, "conflicting_w_obs_fields")
else:
    w_obs_f = float(w_feat)

# Readability & bool checks
if isinstance(ctx.n_readable_stations, bool) or ctx.n_readable_stations != 11:
    return self._result(RULE_STATE_UNCERTAIN, f"unreadable_stations:{ctx.n_readable_stations}/11")
if ctx.dual_grader_agree is not True:
    return self._result(RULE_STATE_UNCERTAIN, "dual_grader_disagreement")

# Gate 3: require ALL boundary-contact cues to be clean
contact_raw = ctx.features.get("boundary_intersection_length_um", 0.0)
if isinstance(contact_raw, (bool, complex, np.complexfloating)) or not isinstance(contact_raw, (int, float, np.number)) or not math.isfinite(float(contact_raw)):
    return self._result(RULE_STATE_TECH_FAIL, "invalid_contact_length")
if (
    float(contact_raw) > 0.0
    or float(ctx.features.get("touches_boundary", 0.0)) > 0.0
    or float(ctx.features.get("n_obscured_stations", 0.0)) > 0.0
    or float(ctx.features.get("min_dist_to_qj_clipped_um", 1.0)) <= 0.0
    or bool(ctx.contact_within_guard_band)
):
    return self._result(RULE_STATE_CLEAN, "deposit_contacts_boundary_or_guardband", proba)
```
*(Also reject `touches_boundary` values not in `{0.0, 1.0}` if desired.)*

---

### MEDIUM

#### MEDIUM-1: `acquire_git_dataset()` silently overwrites the pinned `git_commit` instead of verifying it
- **Location:** `v3/data/acquire.py:420-439`
- **Details:** `BUILTIN_SPECS["vicomtech-wear"]` pins `git_commit="fa7941101847541cdd31339d6481ee61d152d80f"`, yet `acquire_git_dataset()` clones `--depth 1` of the default branch HEAD, overwrites `ds.git_commit = commit` (line 439), and marks every file `"cloned_verified"`. It also omits `--` before `ds.git_repo`.
- **Impact:** Supply-chain / reproducibility drift: upstream commits silently replace the audited dataset snapshot while claiming verified provenance.
- **Minimal Patch:**
```python
    pinned = ds.git_commit
    if not (dest / ".git").exists():
        dest.mkdir(parents=True, exist_ok=True)
        subprocess.run(["git", "clone", "--", ds.git_repo, str(dest)], check=True)
        if pinned:
            subprocess.run(["git", "-C", str(dest), "checkout", "--detach", pinned], check=True)
    commit = subprocess.check_output(["git", "-C", str(dest), "rev-parse", "HEAD"], text=True).strip()
    if pinned and commit != pinned:
        raise RuntimeError(f"Git commit mismatch for {ds.dataset_id}: got {commit}, expected {pinned}")
```

#### MEDIUM-2: `download_resumable()` lacks filename path-traversal check, streaming byte cap, redirect scheme enforcement, and pinned SHA-256 checksums
- **Location:** `v3/data/acquire.py:43,100-102,137-138,167-197`
- **Details:** (1) `final_path = dest_dir / spec.filename` accepts `/` or `..` if called with an untrusted `FileSpec`; (2) downloads write indefinitely to `.part` and only check `expected_size` *after* closing the stream (disk-exhaustion DoS); (3) `allow_redirects=True` allows HTTPS→HTTP downgrade or internal-IP redirects on untrusted URLs; (4) built-in specs pin only `expected_md5` (`expected_sha256` is `None` everywhere).
- **Minimal Patch:**
```python
from urllib.parse import urlparse

def _safe_dest_file(dest_dir: Path, filename: str) -> Path:
    if Path(filename).name != filename or filename in ("", ".", ".."):
        raise ValueError(f"Unsafe filename: {filename!r}")
    root = dest_dir.resolve()
    target = (root / filename).resolve()
    if target.parent != root:
        raise ValueError(f"Path escapes dest_dir: {filename!r}")
    return target

# Enforce https:// on spec.url and verify resp.url scheme after redirect:
if urlparse(spec.url).scheme != "https":
    raise ValueError(f"Refusing non-HTTPS URL: {spec.url!r}")
# ... inside sess.get(..., allow_redirects=True) as resp:
if urlparse(resp.url).scheme != "https":
    raise RuntimeError(f"Redirect downgraded scheme: {resp.url!r}")
# ... inside chunk loop:
max_bytes = spec.expected_size if spec.expected_size is not None else 2 * 1024**3
if downloaded > max_bytes:
    raise RuntimeError(f"Download exceeded byte limit ({max_bytes}) for {spec.filename}")
```
*(Also populate `expected_sha256` in `BUILTIN_SPECS` from the verified `PROVENANCE.json` digests.)*

#### MEDIUM-3: Unbounded archive member `.read()` calls risk zip/tar-bomb memory exhaustion
- **Location:**
  - `v3/data/audit.py:266,346,355,400`
  - `v3/experiments/e04_registration/common.py:96`
  - `v3/experiments/e05_e07_vision/common.py:171,192-193,273,290`
  - `v3/experiments/e05_e07_vision/deposit_recognition.py:128`
- **Details:** `zf.read(info)` and `tf.extractfile(m).read()` decompress entire archive entries directly into RAM without checking `info.file_size` / `m.size` or capping bytes read. (No archive extraction to disk occurs, so **no tar-slip / zip-slip** exists.)
- **Impact:** Crafted or corrupted oversized archive entries can exhaust process memory when auditing untrusted datasets.
- **Minimal Patch:** Add a shared bounded-read helper (e.g., `MAX_MEMBER_BYTES = 50 * 1024 * 1024`):
```python
def read_member_bounded(stream, max_bytes: int = 50 * 1024 * 1024) -> bytes:
    data = stream.read(max_bytes + 1)
    if len(data) > max_bytes:
        raise ValueError(f"Archive member exceeds {max_bytes} bytes")
    return data
```
*(For `ZipInfo`, also reject `info.file_size > max_bytes` before opening, and verify `fobj is not None` before calling `.read()`.)*

#### MEDIUM-4: `missingness.py` miscalibrates MAR missing rates and injects MNAR station bias into MCAR/MAR `partial_map_mean`
- **Location:** `v3/uncertainty/missingness.py:258,324-327`
- **Verified Reproducer (from `v3/uncertainty/results/e10_missingness.json`):**
  - `MAR`: hardcoded `a0 = logit(target) - 0.5` ignores logistic attenuation from `b_w0 * (w0 - 250) ~ N(0, 2.025^2)`:
    - `target=0.05` → `achieved=0.0995` (**2.0× target**)
    - `target=0.15` → `achieved=0.2002` (+5.0 pp)
    - `target=0.25` → `achieved=0.2749` (+2.5 pp)
    - `target=0.35` → `achieved=0.3376` (−1.2 pp)
    - `target=0.45` → `achieved=0.3950` (−5.5 pp)
  - `partial_vals[is_partial]` applies `1.0 - 0.55 * (n_miss_st / 11)` unconditionally across all mechanisms, giving nonzero `partial_map_bias_um` even under MCAR (`-1.305 µm` at 45% missing) and MAR (`-1.194 µm`). (Note: plots only show `partial_map_bias_um` for MNAR, so figure labels remain honest, but JSON values are distorted.)
- **Minimal Patch:**
```python
# Calibrate MAR intercept via the same bisection used for MNAR:
elif mechanism == "MAR":
    b_w0, b_s = 0.045, 0.0
    w_cal = rng.normal(250.0, 45.0, size=20_000)
    lo_a, hi_a = -12.0, 12.0
    for _ in range(40):
        mid = 0.5 * (lo_a + hi_a)
        p_m = float(np.mean(1.0 / (1.0 + np.exp(-np.clip(mid + b_w0 * (w_cal - 250.0), -25.0, 25.0)))))
        if p_m < target_miss_rate:
            lo_a = mid
        else:
            hi_a = mid
    a0 = 0.5 * (lo_a + hi_a)

# Apply within-corner missing-station downward bias ONLY for MNAR:
att = 0.55 * (n_miss_st[is_partial] / N_STATIONS) if mechanism == "MNAR" else 0.0
partial_vals[is_partial] = theta[is_partial] * (1.0 - att) + eps[is_partial]
```

#### MEDIUM-5: `tolerance_sensitivity.py` (E11) hardcodes V2 GUM uncertainties (`10.13 / 11.66 / 21.76 µm`) instead of V3 gate-consistent values (`11.94 / 13.26 / 22.19 µm`)
- **Location:** `v3/stats/tolerance_sensitivity.py:76-79,207-208,324-326` (and echoed in `docs/bachelors-proposal-v3/sections/04-preliminary.tex:48` as `TUR ≤ 0.99`)
- **Details:** `required_metrology_precision()` and `_plot_dashboard()` compare tolerance `δ` against the **V2** budget (`10.13 µm` k=3 target, `11.66 µm` k=2 target, `21.76 µm` k=3 upper), yielding `TUR = 1.48` at `δ=15 µm` and `0.99` at `δ=10 µm`. Under the V3 gate-consistent budget (`E03`: `11.94 / 13.26 / 22.19 µm`), actual TURs are `1.26` (`δ=15`) and `0.84` (`δ=10`). The proposal text mixes both (`TUR = 1.26` in E03 vs `TUR ≤ 0.99` from E11).
- **Minimal Patch:** Replace hardcoded constants with V3 E03 values (or read `v3/uncertainty/results/e03_gum_budget.json` dynamically with fallback), renaming keys to `tur_achieved_U11p94`, `tur_achieved_U13p26`, `tur_achieved_U22p19`, and re-run E11 + update the `0.99 → 0.84` phrase in `04-preliminary.tex:48` (and `proposal_v3.html`). Also widen `lo_int, hi_int = -90.0, 90.0` (`tolerance_sensitivity.py:123`) to `(-np.inf, np.inf)` so future calls with `heavy_tail_t4` do not truncate tails.

---

### LOW

1. **`v3/experiments/e05_e07_vision/deposit_recognition.py:296-297` — Unmasked background dilutes glare/specular features:** `specular_lowsat_frac` and `glare_clipped_frac` average over the entire image rather than `[roi_s]` (unlike every other feature in the same dict), confounding cross-dataset OOD comparisons and `heuristic_flag` (line 500) by black-background area fraction. **Fix:** index `[roi_s]` on both expressions.
2. **`v3/experiments/e05_e07_vision/deposit_recognition.py:128-131` & `common.py:192-195` — Unchecked `extractfile()` / `imdecode()` return values:** `None` raises `AttributeError` or passes `None` into `np.unique()`. **Fix:** guard `fobj = tf.extractfile(m); if fobj is None: continue` and `if arr is None: continue`.
3. **`v3/experiments/e05_e07_vision/segmentation.py:544-552` — Dead code:** `run_tier1_synthetic_benchmark()` constructs 18 synthetic specimens and immediately resets `dataset = []` to construct 24. **Fix:** remove lines 544-550.
4. **`v3/experiments/e05_e07_vision/segmentation.py:123-126` — Boundary subsampling order:** `np.where(b)` produces row-major scan order, not contour arc order; uniform index subsampling slightly biases Hausdorff/BF1 sampling on steep/curved edges. **Fix:** use `cv2.findContours` arc order or document scan-order approximation.
5. **`v3/experiments/e05_e07_vision/measurement_engine.py:428,446` — Unused `side` parameter in edge row pick:** `ys[0]` always picks the topmost foreground row even if `side != "upper_right"`. **Fix:** validate `side in ("upper_right", "top")` or branch `ys[-1]` for lower edges.
6. **`v3/data/schema.py:416-419,510` — File handle leak on exception & colliding `measurement_id`:** `openpyxl.load_workbook` lacks `try/finally: wb.close()`; `load_zenodo_19239341_bundle` uses `f"{obs_id}_VB"`, colliding if a CSV has multiple `"vb"` columns. **Fix:** wrap `wb` in `try/finally` and include a sanitized column suffix in `wid`.
7. **`v3/uncertainty/gum_budget.py:199,524` — Non-rectangular copula correlation & parameter naming:** `rho_g = rho` for `triangular`/`ushaped` marginals is approximate (exact only for `rectangular` via `2*sin(pi*rho/6)` — currently zero impact since `seg_rho=focus_rho=0`); `treatment_hw_um` is used as a normal 1-σ SD (`divisor=1.0`), not a half-width. **Fix:** rename parameter to `treatment_sd_um` and assert/document copula calibration if non-zero `rho` is enabled for non-rectangular terms.
8. **`v3/stats/control_gate.py:45,258`, `v3/stats/sample_size.py:130,434,484`, `v3/uncertainty/label_uncertainty.py:83,104` — Minor NaN / domain guards:** `deff(nan, 0.3)` passes `m_per_insert < 1.0`; `var_het_ratio < 1.0` silently defaults to homogeneous variance; `riley_2020_binary_sample_size` does not assert `r2_cs + delta_r2_nag * max_r2_cs < 1.0` before `math.log`; `eb_posterior_prob_significant` computes `np.var(x, ddof=1)` without guarding `len(x) < 2`. **Fix:** add explicit `math.isfinite` and domain checks.
9. **`docs/bachelors-proposal-v3/build_html_pdf.py:17,161-166` & `v3/verify_artifacts.py:34-40,217-235` — Portability, URL scheme filter & verifier scope:** `CHROME` hardcodes macOS path (no `shutil.which` fallback); `format_ieee_entry()` wraps `url`/`doi` in `<a href>` without validating `https://`/`http://` (safe on current `refs_v3.bib`, fragile if edited); `verify_artifacts.py` skips `docs/bachelors-proposal-v3/`, `README.md`, and `refs/`. **Fix:** validate URL scheme (`urlparse(u).scheme in {"http", "https"}`), fall back via `shutil.which("google-chrome")`, and extend `check_secrets` to `docs/bachelors-proposal-v3/`.

---

### INFO

1. **Hardcoded absolute user paths (portability / minor local-path disclosure):** `21` files in `v3/` contain `89` occurrences of `/Users/ashish/.t3/scratch/...` (mostly `file://` links inside `REPORT.md`, `quality_audit.md`, `mechanical_analysis.md`, `physical_protocol.md`, and JSON `contact_sheet` / `figures` metadata). Replace with repo-relative paths for external sharing.
2. **Unstaged `README.md` link target not yet present:** Working-tree modification to `README.md` links `v3/review/FINAL_DECISION_MEMO.md`, which did not exist yet at audit time (ensure it lands before committing `README.md`).
3. **Misleading comment in `v3/experiments/e04_registration/common.py:489-491`:** Comment contradicts itself on `cv.findTransformECC` warp direction; line 500 states the correct direction matching the code.
4. **Misleading comment in `v3/experiments/e08_e09_e14_sim/morphology_sensitivity.py:366-367`:** Comment says "paired matched magnitude" for protruding/masking draws, but `width_um`/`height_um` are redrawn independently each loop iteration (statistically balanced across 3,000 draws, not pairwise matched).
5. **`v3/run_all_tests.sh:53-54`:** Summary regex counts `passed` and `failed` but not pytest `error` counts (collection failures still exit non-zero via `RC`, so CI safety is preserved).
