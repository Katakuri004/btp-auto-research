"""Build the publication-grade V3 Bachelor's research proposal HTML and PDF (via headless Chrome).

Single source of truth for IEEE-numbered citations (parsed directly from refs_v3.bib),
typography, A4 print pagination, vector SVG diagrams, and verified figures from v3/.
"""
from __future__ import annotations

import html
import re
import subprocess
from pathlib import Path

HERE = Path(__file__).resolve().parent
BIB_PATH = HERE / "refs_v3.bib"
HTML_PATH = HERE / "proposal_v3.html"
PDF_PATH = HERE / "CNC-TURNING-PROPOSAL-V3.pdf"
CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"

TITLE = (
    "Effect of Adhered Material Removal on Optical Flank-Wear Measurement in Carbide CNC Turning: "
    "Protocol, Uncertainty, and Feasibility Analysis"
)
SUBTITLE = "A Conditional Controlled-Removal Metrological Proposal with Preliminary Computational Verification"


def parse_bibtex(path: Path) -> dict[str, dict[str, str]]:
    text = path.read_text(encoding="utf-8")
    entries: dict[str, dict[str, str]] = {}
    i = 0
    n = len(text)
    while i < n:
        at = text.find("@", i)
        if at == -1:
            break
        m = re.match(r"@(\w+)\s*\{\s*([^,\s]+)\s*,", text[at:])
        if not m:
            i = at + 1
            continue
        etype, key = m.group(1).lower(), m.group(2)
        pos = at + m.end()
        fields: dict[str, str] = {"_type": etype, "_key": key}
        depth = 1
        while pos < n and depth > 0:
            while pos < n and text[pos] in " \t\r\n,":
                pos += 1
            if pos >= n or text[pos] == "}":
                pos += 1
                break
            fm = re.match(r"([A-Za-z_][A-Za-z0-9_]*)\s*=\s*", text[pos:])
            if not fm:
                pos += 1
                continue
            fname = fm.group(1).lower()
            pos += fm.end()
            if pos < n and text[pos] == "{":
                pos += 1
                bdepth = 1
                start = pos
                while pos < n and bdepth > 0:
                    if text[pos] == "{":
                        bdepth += 1
                    elif text[pos] == "}":
                        bdepth -= 1
                    pos += 1
                val = text[start : pos - 1]
            elif pos < n and text[pos] == '"':
                pos += 1
                start = pos
                while pos < n and text[pos] != '"':
                    pos += 1
                val = text[start:pos]
                pos += 1
            else:
                start = pos
                while pos < n and text[pos] not in ",}\r\n":
                    pos += 1
                val = text[start:pos].strip()
            fields[fname] = re.sub(r"\s+", " ", val).strip()
        entries[key] = fields
        i = pos
    return entries


def tex_to_unicode(s: str) -> str:
    replacements = {
        r"{\"O}": "Ö", r"{\"o}": "ö", r"{\"u}": "ü", r"{\"a}": "ä", r"{\"e}": "ë",
        r"{\AA}": "Å", r"{\aa}": "å", r"{\l}": "ł", r"{\v s}": "š", r"{\v Z}": "Ž",
        r"{\v c}": "č", r"{\.e}": "ė", r"---": "—", r"--": "–",
    }
    for k, v in replacements.items():
        s = s.replace(k, v)
    s = re.sub(r"\\texttt\{([^}]+)\}", r"\1", s)
    s = s.replace("{", "").replace("}", "")
    return s


def format_authors_ieee(raw: str) -> str:
    parts = [p.strip() for p in re.split(r"\s+and\s+", raw) if p.strip()]
    if len(parts) == 1 and raw.strip().startswith("{"):
        return html.escape(tex_to_unicode(raw))
    out = []
    for p in parts:
        p = tex_to_unicode(p)
        if p.lower() == "others":
            return ", ".join(out[:6]) + ", et al."
        if "," in p:
            last, first = [x.strip() for x in p.split(",", 1)]
        else:
            toks = p.split()
            last, first = toks[-1], " ".join(toks[:-1])
        initials = " ".join(t[0] + "." for t in re.split(r"[\s]+", first) if t and t[0].isalpha())
        out.append(f"{initials} {last}".strip())
    if len(out) > 6:
        return html.escape(", ".join(out[:6]) + ", et al.")
    if len(out) > 2:
        return html.escape(", ".join(out[:-1]) + ", and " + out[-1])
    if len(out) == 2:
        return html.escape(out[0] + " and " + out[1])
    return html.escape(out[0] if out else "")


def format_ieee_entry(e: dict[str, str]) -> str:
    authors = format_authors_ieee(e.get("author", ""))
    title = tex_to_unicode(e.get("title", ""))
    year = html.escape(e.get("year", ""))
    etype = e.get("_type", "misc")
    bits = [f"{authors},"] if authors else []
    if etype == "article":
        bits.append(f'&ldquo;{html.escape(title)},&rdquo;')
        j = html.escape(tex_to_unicode(e.get("journal", "")))
        vol = html.escape(e.get("volume", ""))
        num = html.escape(e.get("number", ""))
        pages = html.escape(tex_to_unicode(e.get("pages", "")))
        jstr = f"<em>{j}</em>"
        if vol:
            jstr += f", vol. {vol}"
        if num:
            jstr += f", no. {num}"
        if pages:
            jstr += f", pp. {pages}" if ("–" in pages or "-" in pages) else f", Art. {pages}"
        if year:
            jstr += f", {year}."
        bits.append(jstr)
    elif etype in {"phdthesis", "mastersthesis"}:
        kind = "Ph.D. dissertation" if etype == "phdthesis" else "M.S. thesis"
        school = html.escape(tex_to_unicode(e.get("school", "")))
        bits.append(f"&ldquo;{html.escape(title)},&rdquo; {kind}, {school}, {year}.")
    else:
        pub = html.escape(tex_to_unicode(e.get("publisher", "")))
        bits.append(f"<em>{html.escape(title)}</em>" + (f", {pub}" if pub else "") + (f", {year}." if year else "."))
    doi = e.get("doi", "").strip()
    url = e.get("url", "").strip()
    if doi:
        d = html.escape(doi)
        bits.append(f'DOI: <a href="https://doi.org/{d}">{d}</a>.')
    elif url:
        u = html.escape(url)
        bits.append(f'Available: <a href="{u}">{u}</a>.')
    return " ".join(bits)


class CitationManager:
    def __init__(self, bib: dict[str, dict[str, str]]):
        self.bib = bib
        self.order: list[str] = []
        self.index: dict[str, int] = {}

    def cite(self, *keys: str) -> str:
        nums = []
        for k in keys:
            if k not in self.bib:
                raise KeyError(f"Undefined citation key: {k}")
            if k not in self.index:
                self.order.append(k)
                self.index[k] = len(self.order)
            nums.append(self.index[k])
        nums.sort()
        # Collapse consecutive ranges (e.g., [1]-[3])
        ranges = []
        i = 0
        while i < len(nums):
            j = i
            while j + 1 < len(nums) and nums[j + 1] == nums[j] + 1:
                j += 1
            if j - i >= 2:
                ranges.append(f"{nums[i]}–{nums[j]}")
            else:
                ranges.extend(str(x) for x in nums[i : j + 1])
            i = j + 1
        return f'<span class="cite">[{", ".join(ranges)}]</span>'

    def render_references_html(self) -> str:
        rows = []
        for k in self.order:
            num = self.index[k]
            rows.append(f'<li id="ref-{num}"><span class="ref-num">[{num}]</span><span class="ref-body">{format_ieee_entry(self.bib[k])}</span></li>')
        return '<ol class="ref-list">' + "\n".join(rows) + "</ol>"


def build_body(c: CitationManager) -> str:
    # Helper shortcut for inline citations
    def ci(*keys: str) -> str:
        return c.cite(*keys)

    return f"""
<!-- HEADER / SECTION 1 -->
<header class="doc-header">
  <div class="doc-kicker">Bachelor&rsquo;s Research Proposal &middot; Department of Mechanical Engineering</div>
  <h1>{html.escape(TITLE)}</h1>
  <p class="subtitle">{html.escape(SUBTITLE)}</p>
  <div class="meta-bar">
    <span><strong>Date:</strong> 27 December 2026</span>
    <span><strong>Status:</strong> Conditional Physical Proposal + Completed Preliminary Computational Verification</span>
    <span><strong>Repository:</strong> <a href="https://github.com/Katakuri004/btp-auto-research">github.com/Katakuri004/btp-auto-research</a></span>
  </div>
  <div class="meta-note">Author name(s), institution, and supervisor fields are intentionally left blank for neutral sharing prior to formal submission.</div>
</header>

<!-- SECTION 2: ABSTRACT -->
<section class="abstract-box">
  <h2>Abstract</h2>
  <p><strong>Engineering Problem.</strong> Optical flank-wear width (<em>VB</em><sub>B</sub>) on cemented-carbide CNC turning inserts is frequently measured while adhered workpiece material—built-up edge (BUE), smeared films, and built-up layers (BUL)—occupies the rake face, cutting edge, or wear-land boundary. Although ISO&nbsp;3685:1993 treats <em>VB</em><sub>B</sub>&nbsp;=&nbsp;0.30&nbsp;mm as a reference tool-life test criterion for steel and cast iron, it is conditional rather than universal; optical shift near a replacement threshold risks either premature tool disposal or delayed replacement of worn inserts.</p>
  <p><strong>Unresolved Gap.</strong> Deposit removal before microscopy is established practice, yet audited WC–Co carbide-turning studies rarely report signed, fixed-station mean <em>VB</em><sub>B</sub> shifts before and after removal. None of the verified turning studies simultaneously integrates (i)&nbsp;naturally worn, deposit-free or low-deposit controls gated by equivalence testing to isolate treatment side effects, (ii)&nbsp;a correlated JCGM&nbsp;100:2008 uncertainty budget separating deposit shifts from remount, reader, and datum variance, and (iii)&nbsp;a JCGM&nbsp;106:2012 / ISO&nbsp;14253-1:2017 guard-banded framework with a fail-safe default. Exhaustive audit confirms zero public turning-image datasets provide paired before/after deposit-removal views of the same cutting edge.</p>
  <p><strong>Proposed Method.</strong> This proposal specifies a controlled, blinded, 11-station Zone-B optical protocol coupling pre- and post-removal imaging with a four-tier control hierarchy, a three-state two one-sided tests (TOST) equivalence control gate, a 16-component correlated uncertainty budget, a seven-state measurement outcome ledger, and a five-state operational rule whose conservative default retains existing approved inspection practice whenever no independently validated rule exists.</p>
  <p><strong>Actual Preliminary Computational Results (Zero Physical Inserts Measured Yet).</strong> Completed, unit-tested CPU-only simulations and public-dataset audits establish seven quantitative design constraints: (1)&nbsp;an inverted outside-CI pause rule wrongly accepts a +10&nbsp;&mu;m harmful control shift 71.7%–89.4% of the time at <em>n</em><sub>clr</sub>&nbsp;=&nbsp;10, whereas TOST holds boundary Type&nbsp;I error &le;&nbsp;0.05; (2)&nbsp;for 24 deposit and 12 control corners (SD&nbsp;=&nbsp;10&nbsp;&mu;m), the clustered two-group difference-in-differences (DiD) 95% half-width is &plusmn;8.77&nbsp;&mu;m normal (&plusmn;10.90&nbsp;&mu;m Welch insert-<em>t</em>), not &plusmn;4.00&nbsp;&mu;m from a single-mean check; (3)&nbsp;Riley et&nbsp;al. (2020) sizing requires 350 independent (560 clustered) corners to develop a confirmatory predictive cleaning rule (<em>p</em>&nbsp;=&nbsp;3–5), keeping predictive modelling strictly exploratory; (4)&nbsp;a gate-consistent (&plusmn;5&nbsp;&mu;m) correlated GUM budget gives <em>U</em><sub><em>k</em>=2</sub>(&Delta;<em>W</em>)&nbsp;=&nbsp;11.94&nbsp;&mu;m (TUR&nbsp;=&nbsp;1.26 at &delta;&nbsp;=&nbsp;15&nbsp;&mu;m; 22.19&nbsp;&mu;m under a 12.5&nbsp;&mu;m upper remount proxy); (5)&nbsp;informative missingness biases complete-case estimates by &minus;0.89 to &minus;5.71&nbsp;&mu;m (95% CI coverage collapsing to 51.3%); (6)&nbsp;on ExtraDrey turning images, burned-in scale-bar annotations capture 100% of unmasked cross-edge RANSAC inliers; and (7)&nbsp;under synthetic regime shift, unguarded classifiers drop from AUC&nbsp;=&nbsp;0.963 to sensitivity 0.478 (worse than always-clean at 10:1 FN:FP cost).</p>
  <p><strong>Planned / Conditional Physical Experiments &amp; Expected Contributions.</strong> Physical machining, chemical cleaning, optical imaging, and subset 3D/SEM-EDS verification remain conditional on institutional equipment, supplier, and EHS approvals (no laboratory access is confirmed today). Track&nbsp;2 (computational backbone plus a 10+10+4 feasibility pilot) is provisionally targeted conditional on access confirmation, with Track&nbsp;3 (computational-only) as the hard fallback. Expected contributions remain proportional to achieved evidence: a verified metrological protocol, uncertainty and sizing framework, public-dataset forensic audit, and—only if pilot gates pass—an unbiased controlled <em>VB</em><sub>B</sub> shift estimate for one alloy–grade pair.</p>
</section>

<div class="notice-strip">
  <strong>Scope &amp; Evidence Status:</strong> Completed quantitative findings reside solely in Section&nbsp;9 (preliminary computational verification and public-dataset audits). <strong>Zero private turning inserts have been machined, treated, or measured.</strong> Physical laboratory work (Sections&nbsp;10, 14–15) is strictly conditional on confirmed access and written EHS approval. All INR figures are tagged <code>ESTIMATE (no vendor quote)</code>.
</div>

<div class="toc-grid">
  <div><strong>I. Foundations</strong><br/>1. Title &amp; Metadata &middot; 2. Abstract &middot; 3. Introduction &amp; Significance &middot; 4. Literature Synthesis &middot; 5. Narrowed Gap &middot; 6. Research Questions &middot; 7. Scope &amp; Track Selection</div>
  <div><strong>II. Framework &amp; Preliminary Results</strong><br/>8. Mechanical &amp; Metrological Framework &middot; 9. Preliminary Computational Results (E01–E14)</div>
  <div><strong>III. Conditional Execution &amp; Governance</strong><br/>10. Experimental SOP &middot; 11. Computational Pipeline &middot; 12. Statistical Plan &middot; 13. GUM Uncertainty &middot; 14. Sample Size &amp; Budget &middot; 15. Validation Gates &middot; 16–20. Contributions, Schedule, Safety, References &amp; Appendices</div>
</div>

<!-- SECTION 3 -->
<h2><span class="sec-num">3.</span> Introduction and Engineering Significance</h2>
<p>Optical flank-wear measurement (<em>VB</em><sub>B</sub>) on cemented-carbide CNC turning inserts underpins tool-life testing, process qualification, surface-integrity assurance, and ground-truth labelling for automated tool condition monitoring (TCM). Under elevated flank contact stress and temperature, microwelding, ductile smearing, built-up edge (BUE), and thin built-up layers (BUL) accumulate on cutting edges and wear lands {ci("ahmed2017edge", "hoier2018topography", "bushlya2024ageing")}. When adhered material overhangs the original cutting edge (<em>p<sub>j</sub></em>), straddles the lower wear-land boundary (<em>q<sub>j</sub></em>), or alters surface reflectance across breached coatings, apparent optical width deviates from the underlying physical wear land.</p>
<p>ISO&nbsp;3685:1993 {ci("iso3685_1993")} specifies <em>VB</em><sub>B</sub>&nbsp;=&nbsp;0.30&nbsp;mm for regular flank wear (<em>VB</em><sub>Bmax</sub>&nbsp;=&nbsp;0.60&nbsp;mm for irregular wear) as a widely cited tool-life testing baseline for steel and cast iron. Critically, <strong>0.30&nbsp;mm is a conditional testing baseline, not a universal industrial replacement limit</strong>. In finish turning, workpiece surface roughness (<em>R<sub>a</sub></em>) or dimensional drift frequently forces tool change prior to 0.30&nbsp;mm; conversely, heavy roughing with modern CVD/PVD inserts routinely proceeds past 0.30&nbsp;mm, and austenitic/duplex stainless steels or nickel superalloys often terminate through notch wear (<em>VB</em><sub>N</sub>), chipping, or plastic deformation {ci("sirtuli2025notch", "svenningsson2026notch")}. Accordingly, 0.30&nbsp;mm serves here strictly as an illustrative reference criterion paired with sensitivity analysis across {html.escape("δ ∈ {5, 10, 15, 20, 30}")}&nbsp;&mu;m.</p>
<p>Error consequences near a replacement limit are sharply <strong>asymmetric</strong>. Over-cleaning or premature indexing (false positive; producer&rsquo;s risk) produces bounded, local technician time, consumable, waste-handling, and EHS-controlled exposure costs. Failing to clean an obscured end-of-life tool (false negative; consumer&rsquo;s risk) allows worn inserts to stay in service, causing out-of-tolerance dimensions, surface-finish scrap, accelerated tertiary wear, sudden insert fracture, spindle downtime, and silent corruption of TCM training labels across batches. Because no plant-floor time-study or cost-accounting data exist in this study, no rupee or cycle-time savings are fabricated; practical significance is framed strictly through decision risk, metrological resolution, and TCM label integrity.</p>

<!-- SECTION 4 -->
<h2><span class="sec-num">4.</span> Critical Literature Synthesis</h2>
<h3>4.1 Prior-Art Synthesis and Primary-Source Findings</h3>
<p>Table&nbsp;1 synthesizes verified turning, milling, sawing, coating-stripping, and optical metrology studies. Access levels are labelled neutrally: <em>FT</em> (verified full text), <em>Abs.</em> (abstract-level record), <em>Cat.</em> (catalogue record; full text pending library inspection), or <em>Thesis</em>. Three findings govern the proposal design: (1)&nbsp;deposit removal prior to microscopy is established practice, not novel by itself; (2)&nbsp;no audited carbide-turning study passes matched, naturally worn deposit-free/low-deposit controls through the identical cleaning cycle; and (3)&nbsp;none combines paired signed mean <em>VB</em><sub>B</sub> contrast with a correlated uncertainty budget and guard-banded decision rule.</p>
<ul>
  <li><strong>Aggressive etching without clean controls:</strong> Holmberg et&nbsp;al. {ci("holmberg2024alloy")} (online Dec.&nbsp;2023, print Jan.&nbsp;2024; CC&nbsp;BY&nbsp;4.0) immersed PVD-coated carbide inserts (<code>CNMG&nbsp;12&nbsp;0408–TS2500</code>) in <em>37% HCl at ~75&nbsp;&deg;C for 1&nbsp;h</em> (stirred every 5&nbsp;min) prior to post-etch SEM <em>VB</em><sub>max</sub> inspection without clean-insert controls or cobalt-leaching verification. Saketi et&nbsp;al. {ci("saketi2019ti64")} (CC&nbsp;BY&nbsp;4.0) applied <em>40% HF for 20&nbsp;min at room temperature</em> on Ti-6Al-4V turning inserts (post-etch only; HF is explicitly excluded here due to fatal toxicity). Baskutis et&nbsp;al. {ci("baskutis2026bue")} (CC&nbsp;BY&nbsp;4.0) used <em>40% aqueous FeCl<sub>3</sub></em> on AISI&nbsp;316L turning inserts for post-etch rake-face damage inspection.</li>
  <li><strong>Alkaline coating attack:</strong> Kretschmer et&nbsp;al. {ci("kretschmer2023stripping")} showed saturated NaOH rapidly strips Al-Cr-N hard coatings while leaving WC–Co intact—warning against alkaline agents on Al-bearing PVD coatings (AlTiN/AlCrN).</li>
  <li><strong>Ambiguous 3D volume jumps &amp; persistent films:</strong> Seid Ahmed et&nbsp;al. {ci("seidahmed2017volume")} (CC&nbsp;BY&nbsp;4.0) paired Alicona 3D imaging and spot EDS before and after HCl etching (Fig.&nbsp;1). Notably, their Fig.&nbsp;6 reports PVD AlTiN wear volume nearly doubling (~2.6&nbsp;&rarr;&nbsp;5.0&times;10<sup>8</sup>&nbsp;&mu;m<sup>3</sup>) despite negligible BUE (~0.2&times;10<sup>8</sup>&nbsp;&mu;m<sup>3</sup>), illustrating confounding by hidden cavities, substrate attack, or 3D registration shifts. Their Table&nbsp;4 prints a typesetting typo (<code>Ni=8415%</code>, EDS&nbsp;6) and Fig.&nbsp;9 mixes 200&times; with 500&times;. Separately, Hoier {ci("hoier2019transfer")} showed sub-micron O-rich transfer films persist after etching on AISI&nbsp;316L inserts, proving visual cleanliness alone does not certify bare carbide.</li>
  <li><strong>Studies without tool etching &amp; non-turning analogies:</strong> Ahmed et&nbsp;al. {ci("ahmed2017edge")} tracked dynamic BUE height/volume and force spikes in AISI&nbsp;304 turning without tool etching (etching addressed workpiece specimens only). Latifzada {ci("latifzada2013estimation")} deferred etching to future work, and Parsi et&nbsp;al. {ci("parsi2020duplex")} separated periodic 45&times; optical <em>VB</em> from terminal etching. In <em>non-turning</em> processes, Holst {ci("holst2025segmentation")} reported manual cleaning lowered automated-to-manual <em>VB</em><sub>max</sub> MAE from 30&nbsp;&mu;m to 12&nbsp;&mu;m in <strong>ball-end milling of nickel alloy 2.4668 (Inconel&nbsp;718)</strong> (46 images; unsigned milling <em>VB</em><sub>max</sub>, not signed turning <em>VB</em><sub>B</sub>). Pan et&nbsp;al. {ci("pan2026masklennet")} (end milling) and Tandler &amp; Möhring {ci("tandler2026sawing")} (metal band sawing; abstract-level record) emphasize tool-disjoint splits and grayscale robustness under fluid reflections.</li>
  <li><strong>Repeatability &amp; registration benchmarks:</strong> Daicu &amp; Oancea {ci("daicu2022methodology")} found an 8&nbsp;&mu;m six-operator range for zone-mean <em>VB</em> versus 68&nbsp;&mu;m locally. Xiang et&nbsp;al. {ci("xiang2026optical")} reported clamped confocal repeatability SD of 1.7–12.5&nbsp;&mu;m (body text; 2.2&nbsp;&mu;m abstract) without unclamp/remount variance. Lazar et&nbsp;al. {ci("lazar2024registration")} registered worn images to unworn edges without deposit removal or control inserts.</li>
  <li><strong>Abstract-level records:</strong> Bushlya et&nbsp;al. {ci("bushlya2024ageing")} (pcBN turning of grey cast iron; CC&nbsp;BY&nbsp;4.0) and Bertolini et&nbsp;al. {ci("bertolini2023uvat")} (ultrasonic vibration-assisted turning of SiC-MMC) are verified at abstract level only; internal etching figures remain pending library inspection and are not cited numerically here.</li>
</ul>

<figure class="fig-block">
  <img src="figures/fig_seidahmed_fig7.jpg" alt="Seid Ahmed 2017 Fig 7 SEM before and after HCl etching" style="max-height:240px;object-fit:contain;">
  <figcaption><strong>Figure 1.</strong> Tilted SEM pair of a PVD AlTiN-coated carbide insert (<code>CNMG432-SM</code>, UNS&nbsp;S32750 wet turning) before (a) and after (b) HCl etching (both 200&times;, 200&nbsp;&mu;m scale bar). Spot EDS confirms local Fe/Cr drop (EDS&nbsp;1&nbsp;&rarr;&nbsp;EDS&nbsp;2), but perspective tilt precludes direct linear <em>VB</em><sub>B</sub> measurement. Reproduced unchanged from Seid Ahmed et&nbsp;al. {ci("seidahmed2017volume")}, Fig.&nbsp;7 (&copy; 2017 the authors, <a href="https://creativecommons.org/licenses/by/4.0/">CC&nbsp;BY&nbsp;4.0</a>).</figcaption>
</figure>

<div class="table-wrap">
  <div class="table-caption">Table 1. Critical Prior-Art Matrix (* Denotes Non-Turning Process; Analogy Only)</div>
  <table class="compact">
    <thead>
      <tr>
        <th style="width:16%;">Study (Access)</th>
        <th style="width:14%;">Workpiece / Tool</th>
        <th style="width:15%;">Process / Treatment</th>
        <th style="width:14%;">Measurement</th>
        <th style="width:12%;">Controls</th>
        <th style="width:11%;">Uncert. / Rule</th>
        <th style="width:18%;">Remaining Gap</th>
      </tr>
    </thead>
    <tbody>
      <tr><td>ISO&nbsp;8688-2:1989* (Cat.) {ci("iso8688_2_1989")}</td><td>Steel, CI; HSS end mill</td><td>End milling*; soft tools, cond. etch</td><td>Qualitative optical</td><td>None</td><td>None / qual.</td><td>Not turning; no quant. bias, recipe, or control</td></tr>
      <tr><td>Seid Ahmed 2017 (FT) {ci("seidahmed2017volume")}</td><td>UNS S32750; CNMG carbide</td><td>Turning; HCl (recipe NR)</td><td>Alicona 3D, opt. <em>VB</em> sep., EDS</td><td>Local EDS only</td><td>None</td><td>Volume &ne; linear <em>VB</em>; Fig.&nbsp;6 jump; no clean ctrl</td></tr>
      <tr><td>Ahmed 2017 (FT) {ci("ahmed2017edge")}</td><td>AISI 304; unctd. WC–Co</td><td>Finish turning; no tool etch</td><td>Keyence BUE, Alicona, force</td><td>None</td><td>None / 0.3&nbsp;mm</td><td>No tool etching or paired bias contrast</td></tr>
      <tr><td>Hoier 2018 (FT, NC-ND) {ci("hoier2018topography")}</td><td>Alloy 718; unctd. WC–Co</td><td>Face turning; dil. HCl (NR)</td><td>SEM, WLI, EBSD</td><td>Visual patch</td><td>None</td><td>Single <em>VB</em>=185&nbsp;&mu;m; no paired delta or ctrl</td></tr>
      <tr><td>Hoier 2019 (Thesis) {ci("hoier2019transfer")}</td><td>AISI 316L; carbide</td><td>Turning; 2-stage etch</td><td>Opt. <em>VB</em><sub>max</sub>, SEM/EDS</td><td>2 steel lots</td><td>None</td><td>O-rich film persisted; no mean <em>VB</em><sub>B</sub> DiD</td></tr>
      <tr><td>Saketi 2019 (FT) {ci("saketi2019ti64")}</td><td>Ti-6Al-4V; unctd. carbide</td><td>Turning; 40% HF, 20&nbsp;min</td><td>Prof., SEM/EDS/AES</td><td>None</td><td>None</td><td>Post-etch only; HF hazard; no clean ctrl</td></tr>
      <tr><td>Holmberg 2024 (FT) {ci("holmberg2024alloy")}</td><td>AM Alloy 718; PVD CNMG</td><td>Turning; 37% HCl, 75&nbsp;&deg;C, 1&nbsp;h</td><td>LOM (some), SEM <em>VB</em><sub>max</sub></td><td>None</td><td>None</td><td>Post-etch only; severe Co-leach risk</td></tr>
      <tr><td>Baskutis 2026 (FT) {ci("baskutis2026bue")}</td><td>AISI 316L; ctd. WNMG</td><td>Turning; 40% aq. FeCl<sub>3</sub></td><td>Opt. + SEM rake face</td><td>None</td><td>None</td><td>Rake post-etch only; no flank <em>VB</em><sub>B</sub></td></tr>
      <tr><td>Bushlya 2024 (Abs.) {ci("bushlya2024ageing")}</td><td>Grey cast iron; pcBN</td><td>Turning; speed-managed BUL</td><td>Opt./SEM/EDS (pending)</td><td>Aged vs. non-aged</td><td>None verified</td><td>Abstract-level; pcBN/GCI &ne; WC–Co/steel</td></tr>
      <tr><td>Bertolini 2023 (Abs.) {ci("bertolini2023uvat")}</td><td>SiC-MMC; NR</td><td>UVAT vs. conv. turning</td><td>Flank wear (pending)</td><td>UVAT vs. CT</td><td>None verified</td><td>Abstract-level; MMC/UVAT differs</td></tr>
      <tr><td>Holst 2025* (Thesis) {ci("holst2025segmentation")}</td><td><strong>Alloy 2.4668 (Inconel&nbsp;718)</strong>; ball mill</td><td>Ball-end milling*; manual clean</td><td>Dino-Lite DL vs. manual <em>VB</em><sub>max</sub></td><td>Pre/post 46 imgs</td><td>None</td><td>Milling*; unsigned <em>VB</em><sub>max</sub> MAE (30&rarr;12&nbsp;&mu;m)</td></tr>
      <tr><td>Daicu 2022 (FT) {ci("daicu2022methodology")}</td><td>Carbide turning inserts</td><td>Turning; no removal</td><td>Microscope, 6 operators</td><td>Repeatability</td><td>Range: 8/68&nbsp;&mu;m</td><td>No deposit removal or remount test</td></tr>
      <tr><td>Xiang 2026 (FT) {ci("xiang2026optical")}</td><td>42CrMo4; turning insert</td><td>Dry turning; no removal</td><td>Robot confocal (clamped)</td><td>3 repeats</td><td>SD 1.7–12.5&nbsp;&mu;m</td><td>Clamped only; no removal or ctrl</td></tr>
      <tr><td>Lazar 2024 (FT) {ci("lazar2024registration")}</td><td>Carbide turning/milling</td><td>CNC; no removal</td><td>Edge-reg. opt. <em>VB</em><sub>max</sub></td><td>2 experts</td><td>Inter-rater</td><td>Registration only; no removal contrast</td></tr>
      <tr><td>Kretschmer 2023 (FT) {ci("kretschmer2023stripping")}</td><td>AlCrN on WC–Co</td><td>Recycling strip (NaOH)</td><td>Interlayer selectivity</td><td>4 bases</td><td>None</td><td>Warns NaOH attacks Al-PVD coatings</td></tr>
      <tr class="highlight-row"><td><strong>This Proposal</strong></td><td>1 steel; 1 WC–Co grade</td><td>Single-pt. turning; stepwise</td><td>11-st. opt. <em>VB</em><sub>B</sub> + 3D/EDS</td><td><strong>Tier 1/2 + TOST</strong></td><td><strong>JCGM 100 + 106</strong></td><td>Conditional on lab &amp; EHS confirmation</td></tr>
    </tbody>
  </table>
</div>

<h3>4.2 Standards Applicability</h3>
<div class="table-wrap">
  <div class="table-caption">Table 2. Normative Scope of Tool-Life and Metrology Standards</div>
  <table>
    <thead>
      <tr>
        <th style="width:27%;">Standard (ID / Access)</th>
        <th style="width:22%;">Normative Process</th>
        <th style="width:25%;">Deposit / Uncertainty Clause</th>
        <th style="width:26%;">Role in This Proposal</th>
      </tr>
    </thead>
    <tbody>
      <tr><td>ISO&nbsp;3685:1993 (ref.&nbsp;9151; Cat.) {ci("iso3685_1993")}</td><td>Single-point turning (steel, cast iron)</td><td>Zones B, C, N; internal wording pending library copy</td><td>Primary metric taxonomy; 0.30&nbsp;mm conditional baseline</td></tr>
      <tr><td>ISO&nbsp;8688-2:1989 (ref.&nbsp;16092; Cat.) {ci("iso8688_2_1989")}</td><td>End milling (HSS cat. scope)</td><td>Cl.&nbsp;7.5: soft removal preferred; report exact method</td><td>Qualitative analogy only; <em>not</em> normative for turning</td></tr>
      <tr><td>JCGM&nbsp;100:2008 (GUM; FT) {ci("jcgm100_2008")}</td><td>General metrology</td><td>Type A/B, correlated RSS, <em>U=ku<sub>c</sub></em>, Annex&nbsp;G.4</td><td>16-component correlated paired &amp; single-state budgets</td></tr>
      <tr><td>JCGM&nbsp;106:2012 (FT) {ci("jcgm106_2012")}</td><td>Conformity assessment</td><td>Cl.&nbsp;8.2–8.3 guard bands; cl.&nbsp;9 consumer/producer risk</td><td>3-state guard-band rules balancing FN vs. FP risk</td></tr>
      <tr><td>ISO&nbsp;14253-1:2017 (Cat.) {ci("iso14253_1_2017")}</td><td>GPS inspection rules</td><td>Default &plusmn;<em>U</em> acceptance, rejection, and indecision zones</td><td>Operational basis for explicit indeterminate outcomes</td></tr>
    </tbody>
  </table>
</div>

<!-- SECTION 5 -->
<h2><span class="sec-num">5.</span> Narrowed Research Gap</h2>
<div class="callout safe">
  <div class="callout-title">Defensible Research Gap (Post-Adversarial Prior-Art Screening)</div>
  <p>No novelty is claimed for etching, before/after imaging, edge registration, GUM budgets, or guard bands individually. The surviving gap is their <strong>controlled integration</strong>: zero public turning-image datasets supply paired before/after deposit-removal views of the same cutting edge, and none of the verified WC–Co carbide-turning studies simultaneously integrates (a)&nbsp;signed, fixed-station mean <em>VB</em><sub>B</sub> before/after contrast, (b)&nbsp;naturally worn, deposit-free or low-deposit controls gated by TOST equivalence to isolate chemical/optical side effects, (c)&nbsp;a correlated paired-difference JCGM&nbsp;100:2008 budget separating deposit shifts from remount, reader, and datum variance, and (d)&nbsp;a JCGM&nbsp;106:2012 / ISO&nbsp;14253-1:2017 three-state guard-band framework marking data-driven cleaning rules <em>exploratory</em> unless externally powered per Riley et&nbsp;al. {ci("riley2020_bmj")}.</p>
</div>
<p class="small-note">Completing a dated Scopus/Web of Science search and legally inspecting the full texts of Bushlya et&nbsp;al. {ci("bushlya2024ageing")}, Bertolini et&nbsp;al. {ci("bertolini2023uvat")}, and ISO&nbsp;3685:1993 {ci("iso3685_1993")} remain required prior to journal submission.</p>

<!-- SECTION 6 -->
<h2><span class="sec-num">6.</span> Research Questions and Hypotheses</h2>
<div class="table-wrap">
  <div class="table-caption">Table 3. Separated Research Questions by Inferential Tier and Feasibility</div>
  <table>
    <thead>
      <tr>
        <th style="width:7%;">ID</th>
        <th style="width:34%;">Operational Research Question</th>
        <th style="width:23%;">Primary Estimand</th>
        <th style="width:17%;">Data Unit / Status</th>
        <th style="width:19%;">Classification</th>
      </tr>
    </thead>
    <tbody>
      <tr><td><strong>RQ1</strong></td><td>For one WC–Co grade/coating turning one steel family, what is the signed paired shift in fixed-station Zone-B mean <em>VB</em><sub>B</sub> after verified stepwise removal vs. matched naturally worn controls?</td><td>&theta;&#770;<sub>DiD</sub>&nbsp;=&nbsp;&Delta;&#772;<sub>1</sub><sup>dep</sup>&nbsp;&minus;&nbsp;&Delta;&#772;<sub>1</sub><sup>clr</sup> (&mu;m), 95% clustered CI, TOST 90% CI vs. &plusmn;&delta;, &sigma;&#770;<sub>exc</sub></td><td>Physical inserts (zero measured yet)</td><td><strong>CONFIRMATORY (Primary)</strong>, gated on pilot PASS</td></tr>
      <tr><td><strong>RQ2</strong></td><td>What are the Gauge R&amp;R variance components, correlated GUM uncertainties (<em>u<sub>c</sub>, U</em>), noise floor, and MNAR sensitivity bounds for paired before/after optical <em>VB</em><sub>B</sub>?</td><td>ANOVA/REML variances, ICC, <em>u</em>(&Delta;<em>W</em>), <em>u</em>(<em>W</em><sub>single</sub>), 7-state counts, Manski bounds</td><td>Pilot/main repeats + simulation</td><td><strong>SECONDARY</strong> (Methodological)</td></tr>
      <tr><td><strong>RQ3</strong></td><td>Can pre-cleaning optical features (<em>f</em><sub>dep</sub>, boundary contact, <em>W</em><sub>0</sub>, readability) predict uncertainty-aware interference or 0.30&nbsp;mm reversals on unseen inserts?</td><td>Out-of-insert sens., spec., cal. slope, Brier, Clopper–Pearson 95% LB</td><td>Needs 350–560+ corners {ci("riley2020_bmj")}</td><td><strong>EXPLORATORY ONLY</strong> (no shop rule claim)</td></tr>
      <tr><td><strong>RQ4</strong></td><td>How do control-gate formulations, clustering, tolerance &delta;, label error, MNAR missingness, and registration safeguards govern study validity?</td><td>OC curves, MC sizing, FP/FN/Brier, bias/coverage, ExtraDrey diagnostics</td><td>Simulation + 6 public CC archives</td><td><strong>SECONDARY</strong> (Computational; <em>done</em>)</td></tr>
    </tbody>
  </table>
</div>
<p><strong>Hypotheses.</strong> <strong>H1 (RQ1):</strong> <em>H</em><sub>0,eq</sub>:&nbsp;|&theta;<sub>DiD</sub>|&nbsp;&ge;&nbsp;&delta; vs. <em>H</em><sub>1,eq</sub>:&nbsp;|&theta;<sub>DiD</sub>|&nbsp;&lt;&nbsp;&delta; (provisional &delta;&nbsp;=&nbsp;15&nbsp;&mu;m; sensitivity across {html.escape("{10, 15, 20, 30}")}&nbsp;&mu;m), paired with excess-spread test <em>H</em><sub>0</sub>:&nbsp;&sigma;<sub>exc</sub><sup>2</sup>&nbsp;=&nbsp;0 detecting opposite-sign cancellation. <strong>H2 (RQ1 control gate):</strong> <em>H</em><sub>0,ctrl</sub>:&nbsp;|&mu;<sub>clr</sub>|&nbsp;&ge;&nbsp;&delta;<sub>eq</sub> vs. <em>H</em><sub>1,ctrl</sub>:&nbsp;|&mu;<sub>clr</sub>|&nbsp;&lt;&nbsp;&delta;<sub>eq</sub> (TOST equivalence). <strong>H3 (RQ2):</strong> Paired <em>u</em>(&Delta;<em>W</em>) falls below uncorrelated RSS because shared calibration, magnification, distortion, and <em>p<sub>j</sub></em>-datum terms cancel, whereas single-state 0.30&nbsp;mm checks retain them. <strong>H4 (RQ4):</strong> Boundary-intersecting deposits dominate total area across mixed morphologies, and structured measurement/missingness bias corrupts downstream TCM models while staying hidden on corrupted test labels.</p>

<!-- SECTION 7 -->
<h2><span class="sec-num">7.</span> Scope, Track Selection, and Limitations</h2>
<p>Because <strong>zero laboratory access is confirmed today</strong> (no booked CNC lathe, carbide insert lot, steel bar stock, microscope, 3D/SEM-EDS slot, EHS approval, fume hood, vendor quote, or retired-insert shop supplier), Table&nbsp;4 compares three execution tracks grounded in completed computational results (E01–E14).</p>
<div class="table-wrap">
  <div class="table-caption">Table 4. Track 1 / 2 / 3 Selection Matrix (Provisional Recommendation: Track 2 Conditional / Track 3 Fallback)</div>
  <table class="compact">
    <thead>
      <tr>
        <th style="width:16%;">Criterion</th>
        <th style="width:27%;">Track 1: Full Physical Campaign</th>
        <th style="width:30%;">Track 2: Comp. + Limited Pilot<br/><span style="font-weight:400;">(Conditional Primary Target)</span></th>
        <th style="width:27%;">Track 3: Computational-Only<br/><span style="font-weight:400;">(Guaranteed Fallback)</span></th>
      </tr>
    </thead>
    <tbody>
      <tr><td><strong>Footprint</strong></td><td>E01–E14 + 54/36/8 main (recruit 68/45/10), <em>k</em>=2, <em>W</em><sub>2</sub>=12, 16 3D/EDS</td><td>E01–E14 + 10/10/4 pilot (recruit 12/12/5), <em>k</em>=3, <em>W</em><sub>2</sub>=4, opt. 2–4 EDS</td><td>E01–E14 only; zero physical turning experiments</td></tr>
      <tr><td><strong>Scientific validity</strong></td><td>Highest for RQ1 <em>if</em> all 8 pilot gates pass; still cannot power RQ3</td><td>High for RQ2/RQ4; low RQ1 power (SE=7.21&nbsp;&mu;m, HW<sub>95</sub>=&plusmn;19.90&nbsp;&mu;m)</td><td>High strictly for math, optical &amp; benchmark claims; zero causal &theta;&#770;<sub>DiD</sub></td></tr>
      <tr><td><strong>Data availability</strong></td><td>0% secured (new private pairs required)</td><td>Small new cohort + 3.28&nbsp;GB public archives</td><td>100% available locally today (6 audited archives)</td></tr>
      <tr><td><strong>Novelty</strong></td><td>Very high (full controlled turning metrology)</td><td>High (empirical MSA + complete audit framework)</td><td>Moderate–high (methodological/data-hygiene niche)</td></tr>
      <tr><td><strong>ME depth</strong></td><td>Very high (tribology, Co-leach EDS, <em>S<sub>a</sub></em>)</td><td>High (real inserts, fixture, cleaning pilot)</td><td>Moderate (tribology/optics theory; no lathe data)</td></tr>
      <tr><td><strong>Est. cost (INR)*</strong></td><td>77,970–3,16,080 (A) / 44,275–2,04,000 (B)</td><td>28,750–1,43,280 (internal low ~29k–50k)</td><td>0 physical lab spend (CPU-only Python)</td></tr>
      <tr><td><strong>Completion risk</strong></td><td><strong>Very high</strong> without confirmed lab/EHS</td><td><strong>Moderate</strong> (1-day trial; comp. backbone intact)</td><td><strong>Low</strong> (zero hardware/EHS/supplier blockers)</td></tr>
      <tr><td><strong>Target venues</strong></td><td><em>CIRP JMST</em>, <em>Prec. Eng.</em>, <em>Wear</em>, <em>Meas.</em></td><td><em>Meas. Sci. Technol.</em>, <em>IJAMT</em>, <em>Prec. Eng.</em></td><td><em>SoftwareX</em>, <em>Data in Brief</em>, <em>Meas.</em> note</td></tr>
    </tbody>
  </table>
  <div class="table-note">*INR bands are <code>ESTIMATE (no vendor quote)</code> incl. 15%–20% contingency. Under Track&nbsp;3, all causal deposit-bias, reagent-efficacy, and cleaning-rule claims are excluded and the title reframes to <em>&ldquo;Measurement Uncertainty, Label Corruption, and Control-Gate Design for Optical Flank-Wear Assessment in CNC Turning.&rdquo;</em> If Track&nbsp;2 executes and Tier&nbsp;1/2 controls fail, &ldquo;Controlled&rdquo; softens to &ldquo;Paired.&rdquo;</div>
</div>
<p><strong>Key Limitations.</strong> (1)&nbsp;Any physical result applies strictly to <em>one</em> carbide grade/coating turning <em>one</em> steel alloy family under one coolant mode; (2)&nbsp;simulation planning SDs, ICCs, latent shifts, and BUE profiles are illustrative pending pilot variance estimation; (3)&nbsp;a bachelor-thesis cohort cannot validate a shop-floor cleaning-skip rule; and (4)&nbsp;public datasets (ExtraDrey, Zenodo&nbsp;19239341, CTU&nbsp;20696006, Vicomtech, ELTE-TCM-46k, Nonastreda) support methodology and hygiene audits only, never causal deposit-removal bias.</p>

<!-- SECTION 8 -->
<h2><span class="sec-num">8.</span> Mechanical, Tribological, and Metrological Framework</h2>
<h3>8.1 Physical Wear, Adhesion, and Chemical-Attack Mechanisms</h3>
<p>Optical flank-wear reading observes an evolving tribological interface governed by five interacting mechanisms: (1)&nbsp;<strong>Adhesive microwelding and transfer</strong>—freshly sheared workpiece metal bonds under high normal stress and temperature; shear within the workpiece leaves smeared metal while sub-interface fracture plucks WC grains or coating islands, hiding cavities behind smear. (2)&nbsp;<strong>BUE vs. BUL</strong>—cyclic, work-hardened BUE overhangs the cutting edge (<em>p<sub>j</sub></em>) and causes protrusion or complete occlusion, whereas thin (&lt;1–10&nbsp;&mu;m) quasi-steady BUL/oxide/sulfide films shift boundary reflectance across <em>q<sub>j</sub></em> {ci("bushlya2024ageing", "hoier2019transfer")}. (3)&nbsp;<strong>Abrasion, diffusion, and plastic sag</strong>—hard inclusions plough directional grooves (capillary etchant traps); elevated temperatures drive Fe/Ni/Cr diffusion into Co and edge softening (~700–850&nbsp;&deg;C). (4)&nbsp;<strong>Coating delamination and cobalt leaching</strong>—breached CVD/PVD coatings expose metallic Co binder inside the wear land; acid reaction <code>Co(s) + 2 HCl(aq) &rarr; CoCl<sub>2</sub>(aq) + H<sub>2</sub>(g)&uarr;</code> dissolves the matrix and weakens WC grains while intact coatings on unused inserts stay shielded. (5)&nbsp;<strong>Speed–temperature confounding</strong>—low <em>V<sub>c</sub></em> favours protruding BUE while high <em>V<sub>c</sub></em> yields oxidation and low visible deposit, creating partial <em>V<sub>c</sub></em> confounding whenever deposit-free controls originate from higher speeds.</p>

<h3>8.2 2D/3D Zone-B Geometry, Parameter Roles, and Modality Limits</h3>
<div class="eq-block">
  <em>w<sub>j</sub></em><sup>(<em>t</em>)</sup> = <em>s</em> (<em>q<sub>j</sub></em><sup>app,(<em>t</em>)</sup> &minus; <em>p<sub>j</sub></em>), &nbsp;&nbsp;
  <em>W</em><sup>(<em>t</em>)</sup> = (1/|<em>J</em>|) &Sigma;<sub><em>j</em>&isin;<em>J</em></sub> <em>w<sub>j</sub></em><sup>(<em>t</em>)</sup>, &nbsp;&nbsp;
  &Delta;<sub>1</sub> = <em>W</em><sup>(0)</sup> &minus; <em>W</em><sup>(1*)</sup>, &nbsp;&nbsp;
  &theta;&#770;<sub>DiD</sub> = &Delta;&#772;<sub>1</sub><sup>dep</sup> &minus; &Delta;&#772;<sub>1</sub><sup>clr</sup>.
</div>
<p>Apparent lower boundaries decompose as <em>q<sub>j</sub></em><sup>app</sup>(0)&nbsp;=&nbsp;<em>q<sub>j</sub></em><sup>true</sup>&nbsp;+&nbsp;&delta;<sub>dep,<em>j</em></sub>&nbsp;+&nbsp;&epsilon;<sub>opt,<em>j</em></sub><sup>(0)</sup> and <em>q<sub>j</sub></em><sup>app</sup>(1*)&nbsp;=&nbsp;<em>q<sub>j</sub></em><sup>true</sup>&nbsp;+&nbsp;&delta;<sub>res,<em>j</em></sub>&nbsp;+&nbsp;<em>a</em><sub>worn,<em>j</em></sub>&nbsp;+&nbsp;&epsilon;<sub>opt,<em>j</em></sub><sup>(1*)</sup>. Critically, <strong>area fraction alone fails</strong>: on a 1.00&times;0.30&nbsp;mm Zone&nbsp;B (0.30&nbsp;mm<sup>2</sup>), a 15&nbsp;&mu;m ribbon smeared along <em>q<sub>j</sub></em> covers just <em>f</em><sub>dep</sub>&nbsp;=&nbsp;5.0% yet shifts mean <em>VB</em><sub>B</sub> by <strong>15&nbsp;&mu;m (100% of &delta;)</strong>. Hence critical-boundary contact within &plusmn;<em>g<sub>q</sub></em> (&plusmn;15&nbsp;&mu;m provisional) governs both control eligibility and exploratory risk. Single-image 2D RGB microscopy <em>cannot</em> infer protrusion vs. cavity height sign, hidden subsurface cavities, coating-breach step depth vs. thin-film interference, BUE volume, edge radius <em>r<sub>&beta;</sub></em>, plastic sag &Delta;<em>p<sub>j</sub></em><sup>phys</sup>, areal roughness <em>S<sub>a</sub></em>, or sub-micron Co-leaching/O-rich chemistry—justifying a stratified 3D profilometry and SEM-EDS verification subset where secured.</p>
<p><strong>Parameter roles (Track&nbsp;A):</strong> <em>V<sub>c</sub></em> is a <em>condition generator / partial confounder</em> (no unpowered confirmatory speed test); <em>f</em>, <em>a<sub>p</sub></em>, alloy/heat lot, carbide grade/coating, geometry (&gamma;, &alpha;, &kappa;<sub><em>r</em></sub>, <em>r<sub>&epsilon;</sub></em>, <em>r<sub>&beta;</sub></em>), and coolant regime are <em>held fixed</em>; hardness and bar lot act as <em>blocking covariates</em>; <em>W</em><sub>0</sub>&nbsp;&isin;&nbsp;[0.10,&nbsp;0.45]&nbsp;mm is the <em>matching stratum</em> (&plusmn;0.05&nbsp;mm).</p>

<figure class="fig-block">
  <img src="figures/fig_geometry_zoneb.svg" alt="ISO 3685 Zone-B fixed-station flank-wear geometry">
  <figcaption><strong>Figure 2.</strong> ISO&nbsp;3685 Zone-B fixed-station coordinate model (11 normal stations, <em>j</em>&nbsp;=&nbsp;0…10), showing original cutting-edge datum <em>p<sub>j</sub></em>, lower wear boundary <em>q<sub>j</sub></em>, guard band &plusmn;<em>g<sub>q</sub></em>, excluded Zones&nbsp;C and&nbsp;N, deposit zones (Z1–Z4), and unworn fiducial/check landmarks outside Zone&nbsp;B.</figcaption>
</figure>

<h3>8.3 Eight Non-Equivalence Dimensions (Artificial vs. Naturally Worn Lands)</h3>
<p>Artificially ground, polished, or EDM-created flank flats (Tier&nbsp;3) <strong>cannot</strong> replace naturally turned wear lands (Tier&nbsp;1/2) as primary causal controls because they diverge across eight physical dimensions: (1)&nbsp;<strong>surface morphology</strong> (directional grooves, smear, thermal cracks trapping etchant vs. uniform grinding striations); (2)&nbsp;<strong>coating removal</strong> (feathered delamination prone to undercutting vs. crisp cutoff); (3)&nbsp;<strong>WC grain exposure</strong> (attritious/cracked/pulled-out grains vs. fresh fractures); (4)&nbsp;<strong>Co binder exposure</strong> (thermally softened, smeared, oxidized, or depleted Co vs. bulk nominal 6–10&nbsp;wt%); (5)&nbsp;<strong>residual stresses</strong> (coupled plastic/thermal gradients vs. mechanical grinding or brittle EDM recast); (6)&nbsp;<strong>surface roughness</strong> (spatially heterogeneous BRDF and wetted area vs. stationary roughness); (7)&nbsp;<strong>chemical susceptibility</strong> (adsorbed fluid, W/Co oxides, Fe/Mn/S/Cr/O films vs. fresh substrate); and (8)&nbsp;<strong>edge geometry</strong> (evolved <em>r<sub>&beta;</sub></em>, recessed <em>p<sub>j</sub></em>, nose curvature vs. idealized plane).</p>

<h3>8.4 Four-Tier Control Hierarchy</h3>
<p>Unused, intact-coated corners suffer degenerate boundaries (<em>W</em><sub>0</sub>&nbsp;&equiv;&nbsp;0, <em>W</em><sub>1</sub>*&nbsp;&ge;&nbsp;0 boundary-censored, {{<em>q<sub>j</sub></em><sup>true</sup>}}&nbsp;=&nbsp;&empty;) and shielded Co binder, leaving <em>E</em>[&theta;&#770;<sub>DiD</sub><sup>unused</sup>]&nbsp;=&nbsp;<em>B</em>&nbsp;+&nbsp;(<em>a</em><sub>worn</sub>&nbsp;&minus;&nbsp;<em>a</em><sub>coat</sub>)&nbsp;&ne;&nbsp;<em>B</em>. Only Tier&nbsp;1/2 worn controls may enter the primary causal contrast (Table&nbsp;5).</p>
<div class="table-wrap">
  <div class="table-caption">Table 5. Four-Tier Control Hierarchy</div>
  <table>
    <thead>
      <tr>
        <th style="width:10%;">Tier</th>
        <th style="width:28%;">Specimen Definition</th>
        <th style="width:22%;">Analytical Role</th>
        <th style="width:12%;">In Primary &theta;&#770;<sub>DiD</sub>?</th>
        <th style="width:28%;">Eligibility &amp; Stress Check</th>
      </tr>
    </thead>
    <tbody>
      <tr><td><strong>Tier 1</strong></td><td>Naturally worn, <em>f</em><sub>dep</sub>=0% optically, matched <em>W</em><sub>0</sub></td><td>Gold-standard counterfactual</td><td><strong>YES</strong></td><td>11/11 readable; 0/11 boundary hits (&plusmn;<em>g<sub>q</sub></em>); dual-grader &kappa;&ge;0.70</td></tr>
      <tr><td><strong>Tier 2</strong></td><td>Naturally worn, 0%&lt;<em>f</em><sub>dep</sub>&le;5% non-intersecting</td><td>Co-primary pragmatic control</td><td><strong>YES (sens.)</strong></td><td>Mandatory 0/11 boundary-hit exclusion; sweep 0/2/5/10%</td></tr>
      <tr><td><strong>Tier 3</strong></td><td>Artificially ground / polished / EDM flat</td><td>Material-response diagnostic</td><td><strong>NO</strong></td><td>Separate table only; never pooled with Tier&nbsp;1/2</td></tr>
      <tr><td><strong>Tier 4</strong></td><td>Unused inserts / sibling corners (<em>W</em><sub>0</sub>=0)</td><td>Coating-integrity &amp; damage check</td><td><strong>NO</strong></td><td>Zero blistering/delamination required; no causal claim</td></tr>
    </tbody>
  </table>
</div>

<h3>8.5 Seven Measurement Outcomes, 3-State Guard Band, and 5-State Safe Operational Rule</h3>
<p>Every recruited corner stays in the intake denominator with <em>exactly one</em> of seven outcome codes: <code>S1&nbsp;fully_measurable_wear_land</code> (11/11), <code>S2&nbsp;partially_obscured_wear_land</code> (1–10/11), <code>S3&nbsp;completely_unreadable_boundary</code> (0/11), <code>S4&nbsp;registration_failure</code> (residual&nbsp;&gt;&nbsp;<em>G</em>), <code>S5&nbsp;incomplete_deposit_removal</code>, <code>S6&nbsp;treatment_damage</code>, and <code>S7&nbsp;unresolved_measurement_state</code>. Individual interference labels follow JCGM&nbsp;106:2012 guard-banding with <em>g</em>&nbsp;=&nbsp;<em>k</em><sub>cov</sub><em>u</em><sub>obs</sub> (<em>k</em><sub>cov</sub>&nbsp;=&nbsp;1.96 two-sided 95% or 1.645 one-sided 95%): <code>SIGNIFICANT</code> (|&Delta;<em>W</em><sub>adj</sub>|&nbsp;&minus;&nbsp;<em>g</em>&nbsp;&gt;&nbsp;&delta;), <code>WITHIN_TOLERANCE</code> (|&Delta;<em>W</em><sub>adj</sub>|&nbsp;+&nbsp;<em>g</em>&nbsp;&le;&nbsp;&delta;), or <code>INDETERMINATE</code> (retained explicitly, never dropped).</p>
<p>Operationally, any binary &ldquo;clean vs. skip&rdquo; rule is replaced by a <strong>five-state safe decision architecture</strong> enforcing the <strong>conservative default</strong>: <em>&ldquo;No reliable cleaning-skip rule is established. Retain the existing approved inspection practice.&rdquo;</em> The states are: <strong>State&nbsp;1</strong> (<em>cleaning indicated</em>: boundary contact, validated risk, or <em>W</em><sub>0</sub> within &plusmn;<em>U</em><sub>single</sub> of 0.30&nbsp;mm); <strong>State&nbsp;2</strong> (<em>cleaning not indicated — within validated conditions only</em>: requires TOST pass, independent validation lower 95% CI sensitivity target, in-domain pass, 11/11 readability, zero boundary hits, and 5%–10% audit rate); <strong>State&nbsp;3</strong> (<em>uncertain/unreadable</em>: abstain and clean if safe or retain SOP); <strong>State&nbsp;4</strong> (<em>out-of-distribution</em>); and <strong>State&nbsp;5</strong> (<em>technical failure</em>).</p>

<!-- SECTION 9 -->
<h2><span class="sec-num">9.</span> Preliminary Computational Results</h2>
<div class="callout warn">
  <div class="callout-title">Epistemic Notice — Completed Computational &amp; Public-Dataset Work Only</div>
  <p>Every result below comes from executed, seeded, unit-tested CPU-only scripts (79/79 <code>pytest</code> checks passing across all seven suites). <strong>Zero private physical turning inserts have been machined, etched, or measured.</strong> Planning SDs, ICCs, and synthetic distributions illustrate mathematical operating characteristics rather than observed shop-floor prevalences.</p>
</div>

<h3>9.1 Control Acceptance Gate Operating Characteristics (E01)</h3>
<p>An inverted gate that pauses only when the <em>entire</em> 95% CI of &Delta;&#772;<sub>1</sub><sup>clr</sup> falls outside [&minus;5,&nbsp;+5]&nbsp;&mu;m accepts iff |<em>x&#772;</em>|&nbsp;&le;&nbsp;&delta;<sub>eq</sub>&nbsp;+&nbsp;<em>t</em><sub>df,0.975</sub><em>s</em>/&radic;<em>n</em>. Because noise widens the acceptance interval unboundedly, at <em>n</em><sub>clr</sub>&nbsp;=&nbsp;10 and SD&nbsp;=&nbsp;10.2–20.0&nbsp;&mu;m it wrongly accepts a <strong>+10&nbsp;&mu;m harmful shift 71.7%–89.4% of the time</strong> (and +15&nbsp;&mu;m 21.2%–70.7%). By contrast, the three-state TOST equivalence gate (90% CI vs. [&minus;&delta;<sub>eq</sub>,&nbsp;+&delta;<sub>eq</sub>]) holds boundary Type&nbsp;I error &le;&nbsp;0.05 and routes underpowered pilots (94.0%–98.8% inconclusive at &theta;&nbsp;=&nbsp;0) to pause rather than clear controls (Fig.&nbsp;3). Ignoring within-insert clustering (ICC&nbsp;=&nbsp;0.30, <em>m</em>&nbsp;=&nbsp;3) inflates boundary Type&nbsp;I error from 0.0502 to 0.0961 (insert-level Student-<em>t</em> restores 0.0432). Gamma skewness (<em>k</em>&nbsp;=&nbsp;1.5) raises Type&nbsp;I error to 0.0901, and 5%–10% outliers (&plusmn;3.5&sigma;) cut power from 0.6898 to 0.3859–0.1956. For 80% TOST power at &theta;&nbsp;=&nbsp;0 (SD&nbsp;=&nbsp;10&nbsp;&mu;m, ICC&nbsp;=&nbsp;0.30), required <em>n</em><sub>clr</sub> is 60 (&plusmn;5&nbsp;&mu;m), 29 (&plusmn;7.5&nbsp;&mu;m), or 19 (&plusmn;10&nbsp;&mu;m).</p>
<figure class="fig-block">
  <img src="figures/e01_gate_comparison_oc.png" alt="E01 inverted gate vs TOST operating characteristics" style="max-height:230px;object-fit:contain;">
  <figcaption><strong>Figure 3.</strong> Operating characteristics comparing an inverted 95% CI pause rule against the three-state TOST equivalence gate at &delta;<sub>eq</sub>&nbsp;=&nbsp;&plusmn;5&nbsp;&mu;m (10,000 MC draws/cell; max MC–analytical discrepancy &lt;0.010).</figcaption>
</figure>

<h3>9.2 Clustered DiD Sizing, Riley (2020) Predictive Sizing &amp; Workload Decomposition (E02)</h3>
<p>For 24 deposit and 12 control corners (SD&nbsp;=&nbsp;10&nbsp;&mu;m), a single-mean check (<em>z</em><sub>0.975</sub>&middot;10/&radic;24&nbsp;=&nbsp;&plusmn;4.00&nbsp;&mu;m) omits both the control arm and clustering. The actual two-group normal 95% half-width is <strong>&plusmn;6.93&nbsp;&mu;m</strong> independent (1.73&times;), <strong>&plusmn;8.77&nbsp;&mu;m</strong> clustered (DEFF&nbsp;=&nbsp;1.6, 2.19&times;), and <strong>&plusmn;10.90&nbsp;&mu;m</strong> under Welch insert-<em>t</em> (df&nbsp;=&nbsp;6.1, 2.73&times;). Monte Carlo verification (8,000 sims/cell) confirms insert-level Welch 95% coverage of 95.0%–95.4% versus naive corner-level coverage of 87.6%–88.0%. Exact Riley et&nbsp;al. {ci("riley2020_bmj", "riley2019_bin", "vansmeden2019")} binary-outcome sizing (<em>p</em>&nbsp;=&nbsp;3–5, &phi;&nbsp;=&nbsp;0.35, <em>C</em>&nbsp;=&nbsp;0.80, shrinkage&nbsp;&ge;&nbsp;0.90) requires <strong>350 independent (560 clustered) corners</strong>—far exceeding naive 10&nbsp;EPV (86–143) and bachelor-thesis cohorts—plus 363 independent (581 clustered) validation corners for 95% sensitivity with lower CI&nbsp;&ge;&nbsp;90% (Fig.&nbsp;4). Equal-<em>n</em> decomposition separates a 5.62&times; headline click drop (87,912&nbsp;&rarr;&nbsp;15,642) into 2.47&times; sample-size reduction (widening HW<sub>95</sub> from &plusmn;5.0 to &plusmn;7.84&nbsp;&mu;m) and 2.28&times; genuine protocol efficiency (mark-once 1.71&times;, <em>k</em>=3&rarr;2 1.50&times;).</p>
<div class="fig-pair">
  <figure><img src="figures/e02_halfwidth_vs_n.png" alt="E02 halfwidth vs N"><figcaption><strong>Figure 4a.</strong> Clustered DiD 95% half-width vs. corner count (E02).</figcaption></figure>
  <figure><img src="figures/e02_riley_vs_epv.png" alt="E02 Riley 2020 vs 10 EPV"><figcaption><strong>Figure 4b.</strong> Riley et&nbsp;al. (2020) sizing vs. 10&nbsp;EPV heuristic (E02).</figcaption></figure>
</div>

<h3>9.3 Correlated 16-Component GUM Budget &amp; Resolution Limits (E03)</h3>
<p>A 16-component correlated JCGM&nbsp;100:2008 model verified by 250,000-draw Gaussian-copula Monte Carlo (<em>u<sub>c</sub></em>&nbsp;=&nbsp;5.970 vs. MC 5.962&nbsp;&mu;m; Cov<sub>01</sub>&nbsp;=&nbsp;4.588 vs. MC 4.570&nbsp;&mu;m<sup>2</sup>; &rho;<sub>eff</sub>&nbsp;=&nbsp;0.208) reconciles the registration acceptance gate: allowing residuals up to <em>G</em>&nbsp;=&nbsp;&plusmn;5.0&nbsp;&mu;m implies uniform <em>u</em><sub>reg</sub>&nbsp;=&nbsp;5.0/&radic;3&nbsp;=&nbsp;2.887&nbsp;&mu;m (23.4% variance share), not 1.5/&radic;3&nbsp;=&nbsp;0.866&nbsp;&mu;m (2.7%). Under target remount SD&nbsp;=&nbsp;5.0&nbsp;&mu;m (<em>k</em>=3, <em>r</em>=3), <strong><em>U</em><sub><em>k</em>=2</sub>(&Delta;<em>W</em>)&nbsp;=&nbsp;11.94&nbsp;&mu;m</strong> (remount 46.8%, registration 23.4%, reader 15.9%), rising to 13.26&nbsp;&mu;m at <em>k</em>=2 and 22.19&nbsp;&mu;m under the 12.5&nbsp;&mu;m upper proxy {ci("xiang2026optical")}. Optical TUR&nbsp;=&nbsp;&delta;/<em>U</em><sub><em>k</em>=2</sub> at &delta;&nbsp;=&nbsp;15&nbsp;&mu;m is only <strong>1.26</strong> (target <em>k</em>=3) or <strong>0.68</strong> (upper proxy); no optical scenario achieves TUR&nbsp;&ge;&nbsp;4 even at &delta;&nbsp;=&nbsp;30&nbsp;&mu;m (Fig.&nbsp;5).</p>
<div class="fig-pair">
  <figure><img src="figures/e03_variance_contributions.png" alt="E03 variance contributions"><figcaption><strong>Figure 5a.</strong> 16-component correlated GUM variance shares (E03).</figcaption></figure>
  <figure><img src="figures/e03_mc_verification_and_tur.png" alt="E03 MC verification and TUR"><figcaption><strong>Figure 5b.</strong> 250k-draw copula MC verification &amp; TUR across &delta; (E03).</figcaption></figure>
</div>

<h3>9.4 Tolerance Sensitivity, MNAR Missingness &amp; Label Uncertainty (E10–E12)</h3>
<p>Sweeping &delta;&nbsp;&isin;&nbsp;{html.escape("{5, 10, 15, 20, 30}")}&nbsp;&mu;m (E11, Fig.&nbsp;11b) shows &delta;&nbsp;=&nbsp;5–10&nbsp;&mu;m is optically unresolvable (TUR&nbsp;&le;&nbsp;0.84 at gate-consistent <em>U</em>=11.94&nbsp;&mu;m; 115–447 corners/grp). At &delta;&nbsp;=&nbsp;15&nbsp;&mu;m, 53/grp achieves HW&nbsp;&le;&nbsp;7.5&nbsp;&mu;m, yet guard-band indeterminacy jumps from 49.7% (&sigma;=5&nbsp;&mu;m) to 95.4% (&sigma;=10.2&nbsp;&mu;m). Under informative MNAR heavy-deposit exclusion (E10, 1,500 campaigns &times; 60 corners), complete-case bias worsens from <strong>&minus;0.89&nbsp;&mu;m (5% miss) to &minus;5.71&nbsp;&mu;m (45% miss)</strong> while nominal 95% CI coverage collapses from 94.1% to <strong>51.3%</strong> (vs. 94.4%–95.9% MCAR/MAR). Under localized BUE spikes (45% of corners), a fixed &plusmn;50&nbsp;&mu;m neighbour envelope is violated 23.2% of the time (43.8% at 80% spikes) and linear interpolation adds +20.95&nbsp;&mu;m bias (RMSE 41.23&nbsp;&mu;m). The pattern-mixture tipping point at 20% missingness (observed mean 12.0&nbsp;&mu;m) is only +15.0&nbsp;&mu;m. For single-corner labelling (E12, <em>N</em>=100,000/prior), demonstrating <code>WITHIN_TOLERANCE</code> at &delta;=15&nbsp;&mu;m is <strong>mathematically impossible</strong> when &sigma;<sub><em>m</em></sub>&nbsp;&ge;&nbsp;7.653&nbsp;&mu;m (<em>k</em>=1.96) or 9.119&nbsp;&mu;m (<em>k</em>=1.645). At &sigma;<sub><em>m</em></sub>=10.2&nbsp;&mu;m (bimodal), naive thresholding yields 19.6% FP, 23.2% FN, and Brier&nbsp;=&nbsp;0.212; guard-banding cuts definitive FP to 0.3% and FN to 0.0% while leaving 93.2% indeterminate (dropping them causes +53.8&nbsp;pp prevalence bias!). Repeat averaging (<em>k</em>=1&rarr;5) lowers indeterminacy to 44.8%; empirical Bayes shrinkage achieves Brier&nbsp;=&nbsp;0.129 (Fig.&nbsp;6).</p>
<div class="fig-pair">
  <figure><img src="figures/e10_mechanisms_bias_coverage.png" alt="E10 MNAR bias and coverage"><figcaption><strong>Figure 6a.</strong> CCA bias &amp; 95% CI coverage under MCAR/MAR/MNAR (E10).</figcaption></figure>
  <figure><img src="figures/e12_naive_vs_guardband.png" alt="E12 naive vs guardband"><figcaption><strong>Figure 6b.</strong> Naive thresholding vs. 3-state guard-band &amp; EB (E12).</figcaption></figure>
</div>

<h3>9.5 Registration, Scale-Bar Pollution &amp; Public-Dataset Vision Audits (E04–E07)</h3>
<p>On ExtraDrey v1.0 {ci("schibsdat2026extradrey")} (<code>CT017_1</code>, <code>CT018_1</code>, <code>CT019_1</code>, <code>CT002_3</code>), E04 reproduced the baseline verdicts identically: 0/11 <code>CT017_1</code> flank silhouette pairs passed (0/11 full datum-transfer routes), and missing-mate triplets yielded <strong>4/42 texture false selections</strong> (0/12 <code>CT018_1</code>; 4/30 <code>CT019_1</code> across 3 distinct targets) plus 1/42 geometry-only false selection. Diagnosis uncovered the root cause: the <strong>burned-in blue 100&nbsp;&mu;m scale bar and annotation strip (<em>y</em>&nbsp;&ge;&nbsp;1344)</strong> attracts 8.0%–13.3% of all 6,000 SIFT keypoints and captures <strong>100.0% of RANSAC inliers</strong> on every unmasked cross-edge wrong pair (6/6) and far-time 0&rarr;360&nbsp;s pair (3/3) (Fig.&nbsp;7a), inflating geometry-only missing-mate false accepts 4&times; (4/42 vs. 1/42). Longitudinal wear erases texture rapidly (0/20 usable <code>CT019_1</code> 0&rarr;<em>t</em> links; Fig.&nbsp;7b), whereas same-time cross-magnification pairs retain 433–967 inliers. On synthetic known transforms, masked <code>SIFT+RANSAC (similarity)</code> achieved TRE&nbsp;=&nbsp;0.117&nbsp;&mu;m (100% @5&nbsp;&mu;m, 1,109&nbsp;ms; 0.632&nbsp;&mu;m at blur &sigma;=4&nbsp;px where ORB drops to 67%), while silhouette alignment reached TRE&nbsp;=&nbsp;106.4&nbsp;&mu;m under boundary deposit.</p>
<div class="fig-pair">
  <figure><img src="figures/e04_scale_bar_pollution.jpg" alt="E04 scale bar pollution"><figcaption><strong>Figure 7a.</strong> Unmasked RANSAC locking 100% onto static 100&nbsp;&mu;m bar (E04).</figcaption></figure>
  <figure><img src="figures/e04_longitudinal_decay.png" alt="E04 longitudinal decay and ROC"><figcaption><strong>Figure 7b.</strong> Longitudinal inlier decay &amp; missing-mate abstention ROC (E04).</figcaption></figure>
</div>
<p>In E05, sub-pixel plateau-FWHM calibration across 316/316 ExtraDrey frames gave 1.0021&nbsp;&mu;m/px at 150&times; (<em>U</em><sub>rel</sub>=1.39%, bar-only, non-traceable) and 1.4877&nbsp;&mu;m/px at 100&times; (<em>U</em><sub>rel</sub>=2.01%; ratio 0.6736 vs. 0.6667); E04's single-peak FWHM (104 FF/FFL frames: 1.00955/1.51232&nbsp;&mu;m/px) agrees within +0.74%/+1.65% inside combined <em>U</em><sub>95</sub>. Across 240 synthetic profiles (Fig.&nbsp;8a), <strong>11 stations accurately tracked mean <em>VB</em><sub>B</sub></strong> (RMSE 0.14–3.03&nbsp;&mu;m) but underestimated <em>VB</em><sub>Bmax</sub> by &gt;15&nbsp;&mu;m on 62.5% of narrow-notch and 75.0% of chipped profiles, requiring continuous scanning for <em>VB</em><sub>Bmax</sub>. On uncalibrated Zenodo&nbsp;19239341 {ci("zenodo19239341")}, the unit firewall refused &mu;m conversion, abstained 174/277 green-overlay images, and verified 103 raw corners strictly in pixels (Spearman &rho;&nbsp;=&nbsp;0.742 vs. CSV area; 104 corners span only 28–29 inserts; only 2/87 numeric <em>VB</em><sub>max</sub>&nbsp;&le;&nbsp;0.30&nbsp;mm). In E06, low-saturation thresholding bled into thermal oxidation on real ExtraDrey views (Otsu RMSE&nbsp;=&nbsp;190.2&nbsp;&mu;m); marker-based Watershed performed best (RMSE&nbsp;=&nbsp;50.5&nbsp;&mu;m, 0% fail) and tool-disjoint RF tracked mean rank (&rho;&nbsp;=&nbsp;0.831; <em>VB</em><sub>Max</sub> RMSE&nbsp;=&nbsp;150.88&nbsp;&mu;m, &rho;<sub>max</sub>&nbsp;=&nbsp;&minus;0.040). Controlled perturbation proved <strong>missing an 85&nbsp;&mu;m notch still yields Dice&nbsp;=&nbsp;0.9895, IoU&nbsp;=&nbsp;0.9792, BF1&nbsp;=&nbsp;0.9504</strong> alongside a &minus;85.0&nbsp;&mu;m <em>VB</em><sub>Bmax</sub> error (5.7&times; tolerance; Fig.&nbsp;8b). In E07, pixel-histogram audits found <strong>zero <code>Adhesion=255</code> or <code>Flank_Wear=85</code> mask pixels</strong> across all downloaded archives; rotating-milling deposit detection (ELTE-TCM-46k {ci("elte_tcm_46k")}, <em>n</em><sub>pos</sub>&nbsp;=&nbsp;2 deposit tools) returned AUROC&nbsp;=&nbsp;0.297 (<em>F</em><sub>1</sub>&nbsp;=&nbsp;0.000). Strong cross-domain shift (KS&nbsp;=&nbsp;0.734–0.842; median <em>W</em><sub>1</sub>&nbsp;=&nbsp;1.41–2.77) prohibits zero-shot model transfer (Fig.&nbsp;8c).</p>
<div class="fig-trio">
  <figure><img src="figures/e05_station_count.png" alt="E05 station count curves"><figcaption><strong>Figure 8a.</strong> Station-count error curves: 11-st. <em>VB</em><sub>B</sub> vs. <em>VB</em><sub>Bmax</sub> (E05).</figcaption></figure>
  <figure><img src="figures/e06_segmentation_mismatch.jpg" alt="E06 IoU vs um mismatch"><figcaption><strong>Figure 8b.</strong> IoU=0.979 notch failure vs. &plusmn;15&nbsp;&mu;m (E06).</figcaption></figure>
  <figure><img src="figures/e07_ood_shift.png" alt="E07 OOD feature shift"><figcaption><strong>Figure 8c.</strong> Cross-domain PCA &amp; Wasserstein-1 shift (E07).</figcaption></figure>
</div>

<h3>9.6 Morphology Sensitivity, Signed Cancellation, Label Corruption &amp; Rule Shift Collapse (E08, E09, E13, E14)</h3>
<p>Physics-informed Zone-B simulation (E08: 6/6 analytic rectangles verified &le;&nbsp;0.05&nbsp;&mu;m; 1,840 stress draws; Fig.&nbsp;9a) revealed that a naive vertical-gradient detector locked onto the inner deposit edge even on <em>interior</em> non-contacting deposits (&minus;29.09&nbsp;&mu;m clean, &minus;39.00&nbsp;&mu;m degraded). In E09 (equal area 24,040&nbsp;&mu;m<sup>2</sup>, 9.6% of Zone&nbsp;B), deposit placement alone swung &Delta;<em>W</em> by <strong>48.1&nbsp;&mu;m</strong> (&minus;24.0 to +24.1&nbsp;&mu;m; Fig.&nbsp;9b). Across 2,000 synthetic corners, boundary contact acted as gatekeeper (partial &rho;&nbsp;=&nbsp;0.693 vs. area 0.231; permutation importance 5.5&times; larger), while conditional on contact, protruding area drove magnitude (<em>R</em><sup>2</sup>&nbsp;=&nbsp;0.634). Across 3,000 mixed protruding/masking corners, <strong>signed cancellation</strong> produced a near-zero mean (&minus;0.098&nbsp;&mu;m; 90% CI [&minus;0.83,&nbsp;+0.64]&nbsp;&mu;m, passing TOST &plusmn;5&nbsp;&mu;m!) while <strong>78.1% of corners exceeded 15&nbsp;&mu;m error</strong> and <strong>23.5% flipped 0.30&nbsp;mm</strong> inside 250–350&nbsp;&mu;m (Fig.&nbsp;9c).</p>
<div class="fig-trio">
  <figure><img src="figures/e08_deposit_gallery.jpg" alt="E08 7 deposit morphologies"><figcaption><strong>Figure 9a.</strong> Seven simulated deposit morphologies (E08).</figcaption></figure>
  <figure><img src="figures/e09_equal_area_importance.png" alt="E09 equal area and feature importance"><figcaption><strong>Figure 9b.</strong> Equal-area 48.1&nbsp;&mu;m swing &amp; importance (E09).</figcaption></figure>
  <figure><img src="figures/e09_signed_cancellation.png" alt="E09 signed cancellation"><figcaption><strong>Figure 9c.</strong> Cancellation hides 78.1% individual errors (E09).</figcaption></figure>
</div>
<p>In E14 (Vicomtech turning sensor dataset {ci("vicomtech_wear")}, 2,054 rows, 13 tools, strict leave-one-tool-out CV, unconfirmed native <code>Vb</code> units; Fig.&nbsp;10a), zero-mean Gaussian noise barely altered HGB (RMSE 36.52&nbsp;&rarr;&nbsp;36.01), whereas +32.6 systematic bias raised clean-test RMSE +33% (48.74) while staying invisible (36.52) on corrupted test labels; proportional bias lowered calibration slope 1.040&nbsp;&rarr;&nbsp;0.891 and nearly tripled P90 flips (1.7%&nbsp;&rarr;&nbsp;5.0%). In E13 (<em>exploratory only</em>; 60 in-domain &amp; 30 shifted disjoint base inserts, 9 observable features), calibrated HGB achieved AUC&nbsp;=&nbsp;0.963, Brier&nbsp;=&nbsp;0.0689, and 10:1 cost&nbsp;=&nbsp;0.199 in-domain (vs. always-clean 0.740), yet <strong>collapsed under synthetic shift</strong>: sensitivity plunged to 0.478 (FNR 52.2%), Brier jumped 2.3&times; (0.1586), intercept drifted +1.645, and 10:1 cost hit 0.902—<em>worse</em> than always-clean (0.623; Fig.&nbsp;10b). Training on naive noisy labels dropped sensitivity 10.6–11.1&nbsp;pp. With <code>model_validated=False</code>, the five-state safe wrapper emitted 0/1,200 skip calls and handled 16/16 adversarial fault/OOD probes safely (Fig.&nbsp;10c).</p>
<div class="fig-trio">
  <figure><img src="figures/e14_label_corruption.png" alt="E14 label corruption"><figcaption><strong>Figure 10a.</strong> Vicomtech LOTO label-corruption curves (E14).</figcaption></figure>
  <figure><img src="figures/e13_roc_calibration_cost.png" alt="E13 ROC calibration cost"><figcaption><strong>Figure 10b.</strong> Shift collapse &amp; 10:1 cost vs. always-clean (E13).</figcaption></figure>
  <figure><img src="figures/e13_risk_coverage.png" alt="E13 risk coverage"><figcaption><strong>Figure 10c.</strong> Risk–coverage Pareto with State-3 abstention (E13).</figcaption></figure>
</div>

<!-- SECTION 10 -->
<h2><span class="sec-num">10.</span> Experimental Methodology (Conditional Physical SOP)</h2>
<div class="callout danger">
  <div class="callout-title">Laboratory-Access &amp; EHS Hard-Stop</div>
  <p>Zero physical lab equipment, supplier streams, chemical reagents, fume hoods, or EHS approvals are confirmed today. <strong>No chemical cleaning may begin</strong> without: (1)&nbsp;signed institutional EHS risk assessment; (2)&nbsp;bench-posted SDS; (3)&nbsp;certified fume hood; (4)&nbsp;approved PPE (nitrile gloves, splash goggles, lab coat, face shield as indicated); (5)&nbsp;neutralization and labeled hazardous-waste storage (zero drain disposal); and (6)&nbsp;qualified supervision. <strong>Hydrofluoric acid (HF) is explicitly excluded</strong> from baseline scope due to severe systemic toxicity.</p>
</div>
<p><strong>Cleaning-Method Validation (Design Level Only).</strong> Because sub-micron O-rich films can remain after etching {ci("hoier2019transfer")}, visual cleanliness alone is insufficient. Treatment success requires: <em>f</em><sub>dep,post</sub>&nbsp;&le;&nbsp;2% of Zone&nbsp;B; 0/11 boundary hits (&plusmn;15&nbsp;&mu;m); median |<em>W</em><sub>1</sub>*&nbsp;&minus;&nbsp;<em>W</em><sub>2</sub>|&nbsp;&le;&nbsp;5&nbsp;&mu;m on the <em>W</em><sub>2</sub> subset; &ge;75% completion within &le;3 cycles; and (if 3D/EDS secured) &ge;90% drop in workpiece Fe/Cr/Ni counts plus protrusion removal. Damage limits require 0/<em>n</em><sub>T4</sub> coating blistering/delamination on Tier&nbsp;4, passing TOST on Tier&nbsp;1/2, zero unexplained &gt;15% 3D volume jump (screening the Seid Ahmed Fig.&nbsp;6 anomaly {ci("seidahmed2017volume")}), and no &gt;20% relative Co/W drop.</p>
<div class="table-wrap">
  <div class="table-caption">Table 6. Design-Level Evaluation of Candidate Deposit-Removal Methods</div>
  <table>
    <thead>
      <tr>
        <th style="width:24%;">Method &amp; Literature Context</th>
        <th style="width:22%;">Coating / WC Impact</th>
        <th style="width:17%;">Co Binder Risk</th>
        <th style="width:11%;">EHS Class</th>
        <th style="width:26%;">Protocol Status</th>
      </tr>
    </thead>
    <tbody>
      <tr><td>Soft mech. stylus (ISO&nbsp;8688-2 cl.&nbsp;7.5*) {ci("iso8688_2_1989")}</td><td>Minimal if softer than coating</td><td>Zero leaching</td><td>Low</td><td><strong>Mandatory first-pass sub-block</strong> (8–12 dep.)</td></tr>
      <tr><td>Dilute HCl, ambient (TBD) {ci("hoier2018topography", "holmberg2024alloy")}</td><td>CVD Al<sub>2</sub>O<sub>3</sub> robust; PVD edge undercut</td><td><strong>High</strong> if hot/conc.</td><td>High</td><td>Primary steel candidate (EHS + Tier&nbsp;1/2 gated)</td></tr>
      <tr><td>Aqueous FeCl<sub>3</sub> (TBD) {ci("baskutis2026bue")}</td><td>Milder on ceramics; stain risk</td><td>Mod.–high (redox)</td><td>Mod.–high</td><td>Stainless-steel alt. (rinse/EDS gated)</td></tr>
      <tr><td>Alkaline / NaOH {ci("kretschmer2023stripping")}</td><td><strong>Strips Al-PVD</strong> (AlCrN/AlTiN)</td><td>Lower than acid</td><td>High</td><td><strong>Excluded for Al-bearing PVD</strong></td></tr>
      <tr><td>40% HF {ci("saketi2019ti64")}</td><td>Aggressive oxide/grain attack</td><td>Unverified</td><td><strong>Extreme</strong></td><td><strong>Explicitly excluded</strong> (baseline)</td></tr>
    </tbody>
  </table>
</div>
<p><strong>Condensed 18-Step Blinded SOP.</strong> Five separated roles enforce blinding: <code>Coordinator</code> (keys/manifest; never reads <em>VB</em><sub>B</sub>), <code>Machinist</code>, non-reader <code>Graders G1/G2</code>, EHS-authorized <code>Etcher</code>, blinded <code>Readers R1–R3</code>, and <code>SEM-Tech</code>. Printable bench sheets (<strong>Forms P0–P6</strong>) live in <code>v3/protocol/recording_templates.md</code> (Appendix&nbsp;A).</p>
<div class="sop-grid">
  <div><strong>1. ID Assignment (P1):</strong> Permanent <code>insert_id</code> (cluster) &amp; corner; verify ISO turning insert.</div>
  <div><strong>2. Eligibility &amp; OOD:</strong> Single alloy/grade/coolant, regular wear 0.10–0.45&nbsp;mm, no notch intrusion.</div>
  <div><strong>3. Cut / Intake:</strong> Track&nbsp;A images fresh <em>p<sub>j</sub></em> then turns MTC bar; Track&nbsp;B screens &ge;40 retired corners.</div>
  <div><strong>4. Calibration (P2):</strong> Pre/post stage micrometer, tilt, lighting, clamp torque.</div>
  <div><strong>5. Zone B &amp; Landmarks:</strong> 11 stations + unworn fiducials + held-back check point outside Zone&nbsp;B.</div>
  <div><strong>6. Pre-Capture (<em>W</em><sub>0</sub>):</strong> <em>k</em>=3 pilot / <em>k</em>=2 main independent kinematic remounts; anti-glare check.</div>
  <div><strong>7. Dual Grading (P3):</strong> <code>G1/G2</code> score <em>f</em><sub>dep</sub>, Z1–Z4, boundary hits (&plusmn;15&nbsp;&mu;m); &ge;20% overlap (&kappa;, ICC).</div>
  <div><strong>8. Matching &amp; Subsets:</strong> Match Tier&nbsp;1/2 (&plusmn;0.05&nbsp;mm <em>W</em><sub>0</sub>); random soft-mech, <em>W</em><sub>2</sub>, &amp; 3D/EDS draws.</div>
  <div><strong>9. Soft-Mech Pre-Pass:</strong> Wood/plastic stylus on subset; image <em>W</em><sub>mech</sub> before any acid.</div>
  <div><strong>10. Stepwise Removal (P5):</strong> EHS-gated; interleave dep./Tier&nbsp;1–2/Tier&nbsp;4 trays (&le;3 cycles); neutralize waste.</div>
  <div><strong>11. Post-Cycle Stop:</strong> Stop at <em>f</em><sub>dep</sub>&le;2% &amp; 0/11 hits, 2-cycle plateau, 3 cycles, or any Tier&nbsp;4 damage.</div>
  <div><strong>12. Post-Capture (<em>W</em><sub>1</sub>*,<em>W</em><sub>2</sub>):</strong> Identical optics &amp; <em>k</em> remounts; extra cycle on <em>W</em><sub>2</sub> subset.</div>
  <div><strong>13. 3D / SEM-EDS (Subset):</strong> Blinded height, &Delta;<em>S<sub>a</sub></em>, volume audit, Co/W ratio, Fe/Cr/Ni/O check.</div>
  <div><strong>14. Registration &amp; Lock:</strong> Unworn features; reject &gt;<em>G</em> (&plusmn;5.0&nbsp;&mu;m prov.); SHA-256 manifest bind.</div>
  <div><strong>15. Blinding Firewall:</strong> Strip metadata, assign <code>blind_img_id</code>, intermix states/tiers; escrow key.</div>
  <div><strong>16. Blinded Read (P4):</strong> <code>R1–R3</code> mark <em>p<sub>j</sub></em> once/pair &amp; click 11 stations; log S1–S7 + cue flag (&ge;10% dupes).</div>
  <div><strong>17. Unblind &amp; Analyze:</strong> Unlock only after SHA-256 reader lock; run scripted V3 pipeline.</div>
  <div><strong>18. Ledger (P6):</strong> Zero silent drops; every corner retains one of S1–S7 in denominator.</div>
</div>

<!-- SECTION 11 -->
<h2><span class="sec-num">11.</span> Computational Methodology</h2>
<p>The reproducible pipeline runs 100% CPU-only (Python&nbsp;3.12.16, NumPy&nbsp;2.5.5, SciPy&nbsp;1.18.1, OpenCV&nbsp;5.1.0, scikit-learn&nbsp;1.10.0, pandas&nbsp;3.1.2, Matplotlib&nbsp;3.11.2, pytest&nbsp;9.2.0). Figure&nbsp;11 summarizes its five stages: SHA-256 verified intake, unit-calibration and specimen-leakage firewalls (<code>assert_no_specimen_leakage()</code>; mandatory masking of burned-in scale bars and green overlays), modular analysis suites (E01–E14), OOD/guard-band abstention defaulting to <code>model_validated=False</code>, and auditable outputs. Offline same-visit QC registration uses masked <code>SIFT+RANSAC (similarity/SE(2) rigid)</code> with spatial-coverage (&ge;3 quadrants, hull&nbsp;&ge;&nbsp;8%, span&nbsp;&ge;&nbsp;600&times;200&nbsp;px) and rotation/scale sanity gates, prohibiting unconstrained homography/affine warps for wear metrology.</p>
<figure class="fig-block">
  <img src="figures/fig_pipeline_arch.svg" alt="Modular CPU-only computational pipeline">
  <figcaption><strong>Figure 11.</strong> Modular CPU-only computational architecture integrating unit firewalls, parent-specimen grouping, and conservative five-state abstention.</figcaption>
</figure>

<!-- SECTION 12 -->
<h2><span class="sec-num">12.</span> Statistical Analysis Plan</h2>
<ul>
  <li><strong>Control Acceptance Gate:</strong> Insert-level cluster means tested via three-state TOST {ci("lakens2017equivalence")} (90% CI vs. [&minus;&delta;<sub>eq</sub>,&nbsp;+&delta;<sub>eq</sub>]), supplemented by trimmed-mean/cluster-bootstrap checks for skewness and outliers. Use &delta;<sub>eq</sub>&nbsp;=&nbsp;&plusmn;5&nbsp;&mu;m only if pilot SD&nbsp;&le;&nbsp;8–10&nbsp;&mu;m and <em>n</em><sub>clr</sub>&nbsp;&ge;&nbsp;36–60; otherwise pre-specify &plusmn;7.5&nbsp;&mu;m explicitly.</li>
  <li><strong>Primary Contrast (RQ1):</strong> Insert-clustered linear mixed-effects model and Welch insert-<em>t</em> CI for &theta;&#770;<sub>DiD</sub>, plus Tier&nbsp;2 cutoff sweeps (0/2/5/10%), continuous <em>f</em><sub>dep</sub> slope, separate <em>p<sub>j</sub></em> vs. <em>q<sub>j</sub></em> shifts, and excess-spread &sigma;&#770;<sub>exc</sub> test.</li>
  <li><strong>Missingness (MNAR):</strong> Complete seven-state ledger, Manski worst-case bounds, pilot-estimated station-correlation bounds, and pattern-mixture tipping points (&delta;<sub>tip</sub>)—no silent dropping or fixed &plusmn;50&nbsp;&mu;m neighbour envelopes.</li>
  <li><strong>Labels &amp; Exploratory ML (RQ3):</strong> Three-state JCGM&nbsp;106:2012 labels plus empirical Bayes posteriors; any exploratory feature screening uses leave-one-insert-out CV, reports TRIPOD+AI metrics {ci("collins2024tripodai")} (calibration slope, Brier, ECE, asymmetric cost, Clopper–Pearson CI), and makes zero shop-floor rule claim.</li>
  <li><strong>Fallback Estimand:</strong> If Tier&nbsp;1/2 controls fail Gate&nbsp;1 or Gate&nbsp;3, report only uncontrolled paired optical shift &Delta;&#772;<sub>1</sub><sup>dep</sup> explicitly labelled as a combined deposit-removal and unquantified substrate effect.</li>
</ul>

<!-- SECTION 13 -->
<h2><span class="sec-num">13.</span> Measurement Uncertainty Framework (JCGM 100:2008)</h2>
<p>Table&nbsp;7 presents the 16-component correlated budget {ci("jcgm100_2008")} propagating Var(&Delta;<em>W</em>)&nbsp;=&nbsp;Var(<em>W</em><sub>0</sub>)&nbsp;+&nbsp;Var(<em>W</em><sub>1</sub>*)&nbsp;&minus;&nbsp;2&Sigma;<sub><em>i</em></sub><em>c</em><sub><em>i</em>,0</sub><em>c</em><sub><em>i</em>,1</sub>&rho;<sub><em>i</em>,01</sub><em>u</em><sub><em>i</em>,0</sub><em>u</em><sub><em>i</em>,1</sub> for the gate-consistent (<em>G</em>=&plusmn;5.0&nbsp;&mu;m rectangular) target <em>k</em>=3, <em>r</em>=3 scenario. Planning proxies (remount 5.0&nbsp;&mu;m target; reader 3.157&nbsp;&mu;m {ci("daicu2022methodology")}; upper proxy 12.5&nbsp;&mu;m {ci("xiang2026optical")}) will be replaced by pilot ANOVA variance components. At <em>n</em>=36 clustered corners (DEFF=1.6), single-measurement <em>U</em><sub><em>k</em>=2</sub>=11.94&nbsp;&mu;m coexists with a 95% mean CI of &plusmn;5.10&nbsp;&mu;m and a 95% single-corner prediction interval of &plusmn;24.72&nbsp;&mu;m; single-state 0.30&nbsp;mm checks retain shared calibration and datum terms (Fig.&nbsp;12a).</p>
<div class="table-wrap">
  <div class="table-caption">Table 7. 16-Component Correlated JCGM 100:2008 Budget (Target <em>k</em>=3, <em>r</em>=3, Gate <em>G</em>=&plusmn;5.0&nbsp;&mu;m Rect.)</div>
  <table class="compact num-table">
    <thead>
      <tr>
        <th style="text-align:left;width:36%;">Uncertainty Component</th>
        <th style="width:7%;">Type</th>
        <th style="width:10%;">Dist.</th>
        <th style="width:9%;"><em>u</em><sub>0</sub> (&mu;m)</th>
        <th style="width:9%;"><em>u</em><sub>1</sub> (&mu;m)</th>
        <th style="width:8%;">&rho;<sub>01</sub></th>
        <th style="width:11%;"><em>u</em>(&Delta;<em>W</em>)</th>
        <th style="width:10%;">Var. (%)</th>
      </tr>
    </thead>
    <tbody>
      <tr><td style="text-align:left;">Remounting error (<em>k</em>=3, &sigma;=5.0&nbsp;&mu;m)</td><td>A</td><td>Normal</td><td>2.887</td><td>2.887</td><td>0.00</td><td>4.082</td><td><strong>46.77</strong></td></tr>
      <tr><td style="text-align:left;">Registration error (gate &plusmn;5.0&nbsp;&mu;m)</td><td>B</td><td>Rect.</td><td>2.887</td><td>0.000</td><td>0.00</td><td>2.887</td><td><strong>23.38</strong></td></tr>
      <tr><td style="text-align:left;">Operator / reader variability (<em>r</em>=3)</td><td>A</td><td>Normal</td><td>1.823</td><td>1.823</td><td>0.15</td><td>2.377</td><td><strong>15.85</strong></td></tr>
      <tr><td style="text-align:left;">Edge localization (&plusmn;1.5&nbsp;&mu;m)</td><td>B</td><td>Rect.</td><td>0.866</td><td>0.866</td><td>0.00</td><td>1.225</td><td>4.21</td></tr>
      <tr><td style="text-align:left;">Treatment-induced shift (<em>W</em><sub>1</sub>* only)</td><td>B</td><td>Normal</td><td>0.000</td><td>1.000</td><td>0.00</td><td>1.000</td><td>2.81</td></tr>
      <tr><td style="text-align:left;">Wear-boundary segmentation</td><td>B</td><td>Tri.</td><td>0.735</td><td>0.408</td><td>0.00</td><td>0.841</td><td>1.98</td></tr>
      <tr><td style="text-align:left;">Focus / depth-of-field</td><td>B</td><td>U-shape</td><td>0.566</td><td>0.566</td><td>0.00</td><td>0.800</td><td>1.80</td></tr>
      <tr><td style="text-align:left;">Static repeatability (<em>k</em>=3)</td><td>A</td><td>Normal</td><td>0.462</td><td>0.462</td><td>0.00</td><td>0.653</td><td>1.20</td></tr>
      <tr><td style="text-align:left;">Optical diffraction</td><td>B</td><td>Rect.</td><td>0.375</td><td>0.375</td><td>0.25</td><td>0.460</td><td>0.59</td></tr>
      <tr><td style="text-align:left;">Illumination variation</td><td>B</td><td>Rect.</td><td>0.346</td><td>0.346</td><td>0.20</td><td>0.438</td><td>0.54</td></tr>
      <tr><td style="text-align:left;">Shared calibration drift</td><td>B</td><td>Rect.</td><td>0.289</td><td>0.000</td><td>0.00</td><td>0.289</td><td>0.23</td></tr>
      <tr><td style="text-align:left;">Missing boundary segments (<em>W</em><sub>0</sub> only)</td><td>B</td><td>Rect.</td><td>0.289</td><td>0.000</td><td>0.00</td><td>0.289</td><td>0.23</td></tr>
      <tr><td style="text-align:left;">Pixel calibration (shared micrometer)</td><td>B</td><td>Rect.</td><td>0.866</td><td>0.866</td><td>0.95</td><td>0.274</td><td>0.21</td></tr>
      <tr><td style="text-align:left;">Magnification / telecentricity</td><td>B</td><td>Rect.</td><td>0.520</td><td>0.520</td><td>0.90</td><td>0.232</td><td>0.15</td></tr>
      <tr><td style="text-align:left;">Lens distortion</td><td>B</td><td>Rect.</td><td>0.289</td><td>0.289</td><td>0.90</td><td>0.129</td><td>0.05</td></tr>
      <tr><td style="text-align:left;">Original-edge datum <em>p<sub>j</sub></em> (registered)</td><td>B</td><td>Rect.</td><td>1.732</td><td>1.732</td><td>1.00</td><td>0.000</td><td>0.00</td></tr>
      <tr class="highlight-row"><td style="text-align:left;"><strong>Combined / Expanded (<em>k</em>=2)</strong></td><td colspan="2">Cov<sub>01</sub>=4.588&nbsp;&mu;m<sup>2</sup></td><td><strong>5.133</strong></td><td><strong>4.298</strong></td><td>&rho;=0.208</td><td><strong>5.970</strong></td><td><strong><em>U</em>=11.939&nbsp;&mu;m</strong></td></tr>
    </tbody>
  </table>
</div>
<div class="fig-pair">
  <figure><img src="figures/e03_paired_vs_single_crossing.png" alt="E03 paired vs single crossing"><figcaption><strong>Figure 12a.</strong> Paired vs. single-state 0.30&nbsp;mm crossing uncertainty (E03).</figcaption></figure>
  <figure><img src="figures/e11_tolerance_dashboard.png" alt="E11 tolerance dashboard"><figcaption><strong>Figure 12b.</strong> Tolerance sensitivity dashboard across &delta;=5–30&nbsp;&mu;m (E11).</figcaption></figure>
</div>

<!-- SECTION 14 -->
<h2><span class="sec-num">14.</span> Sample Size, Precision, Workload &amp; Itemized INR Budget</h2>
<div class="table-wrap">
  <div class="table-caption">Table 8. Provisional Pilot &amp; Main-Study Sizing (<em>m</em>=3, ICC=0.30, <em>r</em>=3 Readers, 11 Stations, Mark-Once)</div>
  <table class="compact num-table">
    <thead>
      <tr>
        <th style="text-align:left;width:19%;">Design Option</th>
        <th>Inserts (d/c/u)</th>
        <th>Corners (d/c/u)</th>
        <th>Recruit w/ Attr.</th>
        <th><em>k</em>/<em>W</em><sub>2</sub></th>
        <th>SD (d/c)</th>
        <th>SE (&mu;m)</th>
        <th>HW<sub>95</sub> <em>t</em></th>
        <th>TOST &plusmn;15 (0/5)</th>
        <th>Capt./Read.</th>
        <th>Clicks (attr.)</th>
      </tr>
    </thead>
    <tbody>
      <tr><td style="text-align:left;">Pilot (Feas. &amp; MSA)</td><td>4/4/2</td><td>10/10/4</td><td>15%&rarr;12/12/5</td><td>3/4</td><td>15/10</td><td>7.21</td><td>&plusmn;19.90</td><td>0.235 / 0.195</td><td>156/468</td><td>5,940 (7,095)</td></tr>
      <tr><td style="text-align:left;">Lean Track A</td><td>12/8/2</td><td>36/24/6</td><td>20%&rarr;45/30/8</td><td>2/8</td><td>12/8</td><td>3.27</td><td>&plusmn;6.86</td><td>0.994 / 0.903</td><td>280/840</td><td>11,418 (14,223)</td></tr>
      <tr class="highlight-row"><td style="text-align:left;"><strong>Rec. Main (Primary)</strong></td><td><strong>18/12/3</strong></td><td><strong>54/36/8</strong></td><td><strong>20%&rarr;68/45/10</strong></td><td><strong>2/12</strong></td><td><strong>15/10</strong></td><td><strong>3.33</strong></td><td><strong>&plusmn;6.83</strong></td><td><strong>0.994 / 0.900</strong></td><td><strong>416/1,248</strong></td><td><strong>16,962 (21,087)</strong></td></tr>
      <tr><td style="text-align:left;">High-Precision Main</td><td>40/40/4</td><td>120/120/10</td><td>20%&rarr;150/150/13</td><td>2/16</td><td>15/15</td><td>2.45</td><td>&plusmn;4.88</td><td>1.000 / 0.992</td><td>1,032/3,096</td><td>42,306 (52,701)</td></tr>
    </tbody>
  </table>
  <div class="table-note">Variable cluster sizes (CV<sub><em>m</em></sub>=0.35) raise DEFF from 1.600 to 1.710. On the recommended 98-corner cohort, mark-once registration + <em>k</em>=3&rarr;2 (incl. <em>W</em><sub>2</sub>=12) cuts clicks <strong>2.29&times;</strong> (38,808&rarr;16,962) at <em>equal n</em> (~9.4–17.6&nbsp;h combined across 3 readers at illustrative 20–30 clicks/min, excluding capture/etching/setup).</div>
</div>
<figure class="fig-block">
  <img src="figures/e02_workload_decomposition.png" alt="E02 workload decomposition" style="max-height:190px;object-fit:contain;">
  <figcaption><strong>Figure 13.</strong> Equal-<em>n</em> workload decomposition separating true protocol efficiency from sample-size reduction (E02).</figcaption>
</figure>

<div class="table-wrap">
  <div class="table-caption">Table 9. Itemized Planning Budget in INR — ALL Entries <code>ESTIMATE (no vendor quote)</code></div>
  <table class="compact num-table">
    <thead>
      <tr>
        <th style="text-align:left;width:44%;">Budget Category (Internal Subsidized &ndash; External Commercial)</th>
        <th style="width:18%;">Pilot Only<br/>(10–12 ins.)</th>
        <th style="width:20%;">Rec. Main Track A<br/>(33–42 ins.)</th>
        <th style="width:18%;">Track B Retired<br/>Stream</th>
      </tr>
    </thead>
    <tbody>
      <tr><td style="text-align:left;">Consumables (wipes, vials, trays, labels, degreaser, swabs)</td><td>2,500–6,000</td><td>5,000–12,000</td><td>4,500–11,000</td></tr>
      <tr><td style="text-align:left;">Carbide inserts (1 ISO grade/lot; INR 600–1,200 ea.)</td><td>6,000–14,400</td><td>19,800–50,400</td><td>3,000–12,000</td></tr>
      <tr><td style="text-align:left;">Traceable steel bar lot + MTC</td><td>2,500–6,000</td><td>7,000–18,000</td><td>0 (N/A)</td></tr>
      <tr><td style="text-align:left;">CNC lathe time (1 shift pilot; 2–3 shifts main)</td><td>1,500–12,000</td><td>5,000–36,000</td><td>0 (N/A)</td></tr>
      <tr><td style="text-align:left;">Microscope, 3D profilometry &amp; SEM-EDS slots</td><td>2,000–16,000</td><td>12,000–55,000</td><td>12,000–55,000</td></tr>
      <tr><td style="text-align:left;">Certified stage micrometer calibration artefact (reusable)</td><td>4,000–15,000</td><td>4,000–15,000</td><td>4,000–15,000</td></tr>
      <tr><td style="text-align:left;">Kinematic seating fixture (machined block + dowels + clamp)</td><td>3,500–12,000</td><td>5,000–16,000</td><td>5,000–16,000</td></tr>
      <tr><td style="text-align:left;">Reagents, PPE, neutralizer, haz-waste, wood/plastic styli</td><td>3,000–10,000</td><td>6,000–18,000</td><td>6,000–18,000</td></tr>
      <tr><td style="text-align:left;">Technician / reader support (excl. BTP student = 0)</td><td>0–10,000</td><td>4,000–25,000</td><td>4,000–25,000</td></tr>
      <tr><td style="text-align:left;">ISO&nbsp;3685:1993 access (library loan vs. direct purchase)</td><td>0–18,000</td><td>0–18,000</td><td>0–18,000</td></tr>
      <tr><td style="text-align:left;">Contingency (15%–20%)</td><td>3,750–23,880</td><td>10,170–52,680</td><td>5,775–34,000</td></tr>
      <tr class="highlight-row"><td style="text-align:left;"><strong>TOTAL PLANNING BAND (Track 3 = INR 0)</strong></td><td><strong>28,750–1,43,280</strong></td><td><strong>77,970–3,16,080</strong></td><td><strong>44,275–2,04,000</strong></td></tr>
    </tbody>
  </table>
</div>

<!-- SECTION 15 -->
<h2><span class="sec-num">15.</span> Validation and Acceptance Criteria</h2>
<p><strong>Eight Prespecified Pilot Stop/Go Gates.</strong> Pilot corners are excluded from confirmatory main-study estimates. Advancing from pilot to Track&nbsp;1 requires formal supervisor sign-off across all eight gates: (1)&nbsp;<strong>worn-control yield</strong> &ge;8/10 Tier&nbsp;1/2 with &kappa;&ge;0.70 (fail &lt;5/10 or &kappa;&lt;0.50); (2)&nbsp;<strong>removal completeness</strong> &ge;75% clear in &le;3 cycles (fail &lt;60%); (3)&nbsp;<strong>TOST &amp; damage</strong> 90% CI wholly inside [&minus;&delta;<sub>eq</sub>,&nbsp;+&delta;<sub>eq</sub>], 0/4 Tier&nbsp;4 damage, no &gt;20% Co/W drop (inconclusive if crossing; fail if outside or damaged); (4)&nbsp;<strong>optical TUR</strong> &ge;1.5 (fail &lt;1.0); (5)&nbsp;<strong>registration</strong> &ge;80% pass gate&nbsp;<em>G</em> (fail &lt;65%); (6)&nbsp;<strong>re-sizing cap</strong> &le;150 deposit corners using upper 80% SD limit; (7)&nbsp;<strong>workload realism</strong>; and (8)&nbsp;<strong>budget realism</strong>.</p>
<div class="table-wrap">
  <div class="table-caption">Table 10. Exact Clopper–Pearson Validation Requirements (Independent Validation Set, 30% Prevalence)</div>
  <table class="num-table">
    <thead>
      <tr>
        <th style="text-align:left;">Min. Lower 95% Bound on Sensitivity</th>
        <th>Allowed FN</th>
        <th>1-Sided 95% LB (<em>n</em><sub>pos</sub>)</th>
        <th>2-Sided 95% LB (<em>n</em><sub>pos</sub>)</th>
        <th>Unclustered <em>N</em><sub>val</sub> (&times;1.6 clustered)</th>
      </tr>
    </thead>
    <tbody>
      <tr><td style="text-align:left;">&ge;&nbsp;90%</td><td>0 / 1 / 2 FN</td><td>29 / 46 / 61</td><td>36 / 54 / 70</td><td>120 / 180 / 234 (192–375)</td></tr>
      <tr><td style="text-align:left;">&ge;&nbsp;95%</td><td>0 / 1 / 2 FN</td><td>59 / 93 / 124</td><td>72 / 110 / 142</td><td>240 / 367 / 474 (384–759)</td></tr>
      <tr><td style="text-align:left;">&ge;&nbsp;99%</td><td>0 / 1 / 2 FN</td><td>299 / 473 / 628</td><td>368 / 555 / 720</td><td>1,227 / 1,850 / 2,400 (1,964–3,840)</td></tr>
    </tbody>
  </table>
</div>
<figure class="fig-block">
  <img src="figures/fig_decision_flowchart.svg" alt="5-state conservative decision flowchart" style="max-height:430px;object-fit:contain;">
  <figcaption><strong>Figure 14.</strong> Conservative five-state ordered decision architecture governing technical validity, OOD exclusion, three-state TOST control equivalence, unreadable/MNAR states, independent validation gating, and the fail-safe default (retain existing approved inspection practice).</figcaption>
</figure>

<!-- SECTION 16 -->
<h2><span class="sec-num">16.</span> Expected Contributions</h2>
<ul>
  <li><strong>Delivered Foundation (Track 3):</strong> Complete statistical gate and clustered DiD sizing verification (E01–E02, E11); 16-component correlated JCGM&nbsp;100:2008 budget (E03); JCGM&nbsp;106:2012 guard-band and MNAR analyses (E10, E12); forensic audit of six public machining archives (E04–E07); physics-informed morphology/cancellation and downstream label-corruption benchmarks (E08–E09, E14); and the five-state safe wrapper (E13).</li>
  <li><strong>Conditional on Track 2 Pilot:</strong> Empirical Gauge R&amp;R variance components, real optical TUR, worn-control yield and dual-grader &kappa;, registration pass rate, and cleaning-method feasibility (or documented failure modes).</li>
  <li><strong>Conditional on Track 1 Full Campaign (Pilot PASS):</strong> Controlled, equivalence-gated, correlated-uncertainty estimate of signed Zone-B mean <em>VB</em><sub>B</sub> shift after deposit removal for one WC–Co grade turning one steel alloy family.</li>
  <li><strong>Explicitly Not Promised:</strong> Universal cross-alloy cleaning rules, validated ML &ldquo;skip-clean&rdquo; classifiers, or generalized plant cost savings.</li>
</ul>

<!-- SECTION 17 -->
<h2><span class="sec-num">17.</span> Schedule, Resources, and Risk Management</h2>
<div class="table-wrap">
  <div class="table-caption">Table 11. Indicative 16-Week Schedule, Milestones &amp; Risk Mitigation</div>
  <table class="compact">
    <thead>
      <tr>
        <th style="width:10%;">Weeks</th>
        <th style="width:36%;">Activities &amp; Deliverables</th>
        <th style="width:20%;">Go/No-Go Milestone</th>
        <th style="width:34%;">Primary Risk &amp; Mitigation</th>
      </tr>
    </thead>
    <tbody>
      <tr><td>1–2</td><td>Library checks (ISO&nbsp;3685, Bushlya, Bertolini), Scopus/WoS search, local quotes, EHS submission</td><td><strong>M1:</strong> Lab/EHS lock</td><td>No lab/EHS confirmation &rarr; pivot cleanly to Track&nbsp;3</td></tr>
      <tr><td>3–5</td><td>Fixture fabrication, micrometer check, Track&nbsp;A trial or Track&nbsp;B intake (&ge;40 corners), blinding setup</td><td>Pilot readiness</td><td>Fixture tilt/glare &rarr; tune illumination &amp; clamp torque</td></tr>
      <tr><td>6–8</td><td>Execute 10+10+4 pilot, soft-mech + EHS cycles, blinded reading, opt. 3D/EDS, evaluate 8 gates</td><td><strong>M2:</strong> Pilot vote</td><td>Controls fail/inconclusive &rarr; fallback estimand / Track&nbsp;2 close</td></tr>
      <tr><td>9–12</td><td>Track&nbsp;1 main campaign (only if M2 PASS + funded) <em>or</em> Track&nbsp;2 extended MSA / Track&nbsp;3 deep-dive</td><td>Mid-campaign audit</td><td>Attrition/fatigue &rarr; 20% buffer, breaks, intra-reader dupes</td></tr>
      <tr><td>13–14</td><td>Unblinding, locked stats/GUM/MNAR pipeline, sensitivity sweeps, figures, code/test freeze</td><td>Analysis freeze</td><td>High indeterminacy &rarr; 3-state labels + conservative default</td></tr>
      <tr><td>15–16</td><td>Thesis authoring, archived DOI bundle, defense preparation</td><td><strong>M3:</strong> Final freeze</td><td>Overclaiming &rarr; align every claim strictly with achieved track</td></tr>
    </tbody>
  </table>
</div>

<!-- SECTION 18 -->
<h2><span class="sec-num">18.</span> Safety, Ethics, Reproducibility, and AI-Assistance Disclosure</h2>
<p><strong>Safety.</strong> Chemical cleaning requires written EHS approval, bench-posted SDS, certified fume hood, full PPE, neutralization, and labeled hazardous-waste storage (zero drain disposal). Hydrofluoric acid is excluded; alkaline agents are excluded for Al-bearing PVD coatings. Turning trials follow workshop guarding, eye protection, and lockout/tagout rules. <strong>Ethics.</strong> Reader/grader participation uses informed consent and anonymized IDs (<code>R1–R3</code>, <code>G1–G2</code>); logs evaluate protocol precision, never staff performance.</p>
<p><strong>Reproducibility.</strong> Computational modules log fixed random seeds, runtime, software versions, and JSON manifests (master manifest records exact git commit SHAs across all 14 experiments), backed by automated <code>pytest</code> suites (<strong>79/79 passing</strong>: E01/E02/E11 12/12; E03/E10/E12 19/19; data schema/audit 12/12; E04 7/7; E05–E07 11/11; E08/E09/E14 10/10; E13 8/8). Public datasets remain read-only with SHA-256 checksums and CC-compatible attribution.</p>
<p><strong>AI-Assistance Disclosure.</strong> Large language model and agentic software tools assisted with literature-screening scripts, statistical/uncertainty simulation code, unit tests, figure generation, and proposal drafting/editing. All mathematical derivations, citations, DOIs, software test outputs, and factual claims were cross-checked programmatically against primary records, official BIPM/DOI metadata, and repository artifacts. No experimental data, micrographs, vendor quotes, or bibliographic entries were fabricated. Human author(s) and supervisor retain full responsibility for final scientific verification, EHS compliance, and submission approval.</p>

<!-- SECTION 19: REFERENCES -->
<h2><span class="sec-num">19.</span> References</h2>
<!--REFERENCES_PLACEHOLDER-->

<!-- SECTION 20: APPENDICES -->
<h2><span class="sec-num">20.</span> Technical Appendices</h2>
<h3>Appendix A. Printable Bench Templates (Forms P0–P6)</h3>
<p>Role-firewalled printable forms and locked CSV equivalents reside in <code>v3/protocol/recording_templates.md</code>: <strong>P0</strong>&nbsp;(pre-experiment EHS &amp; gate cover), <strong>P1</strong>&nbsp;(specimen provenance &amp; 4-tier control assignment), <strong>P2</strong>&nbsp;(optical calibration, micrometer drift &amp; check-landmark registration log), <strong>P3</strong>&nbsp;(non-reader dual deposit grading; isolated from readers), <strong>P4</strong>&nbsp;(blinded 11-station reading sheet with S1–S7 codes), <strong>P5</strong>&nbsp;(stepwise removal, soft-mech, 3D/SEM-EDS &amp; waste log), and <strong>P6</strong>&nbsp;(quarantine, failure &amp; missingness reconciliation ledger).</p>

<h3>Appendix B. Audited Public Dataset Registry</h3>
<div class="table-wrap">
  <div class="table-caption">Table A1. Six Open Public Machining Datasets Audited Locally (3.28&nbsp;GB, Read-Only, SHA-256 Verified)</div>
  <table class="compact">
    <thead>
      <tr>
        <th style="width:19%;">Dataset ID</th>
        <th style="width:20%;">Process / Local Count</th>
        <th style="width:12%;">Licence</th>
        <th style="width:15%;">Calibration</th>
        <th style="width:34%;">Role &amp; Key Audit Finding</th>
      </tr>
    </thead>
    <tbody>
      <tr><td><code>extradrey-v1</code> {ci("schibsdat2026extradrey")}</td><td>Turning; 4 TARs (316 JPGs)</td><td>CC0 / PDM</td><td>Burned 100&nbsp;&mu;m bar</td><td>E04–E08 benchmark; 0 <code>Adhesion=255</code> px; rainbow glare</td></tr>
      <tr><td><code>zenodo-19239341</code> {ci("zenodo19239341")}</td><td>Turning; 277 JPGs (28–29 ins.)</td><td>CC&nbsp;BY&nbsp;4.0</td><td>None (px only)</td><td>174 green overlays; only 2/87 <em>VB</em><sub>max</sub>&le;0.30&nbsp;mm; 104 corners&ne;inserts</td></tr>
      <tr><td><code>ctu-20696006</code> {ci("ctu20696006")}</td><td>Turning; 16 PNGs</td><td>CC&nbsp;BY&nbsp;4.0</td><td>Low-res bar</td><td>50% exact dup. PNGs; heavy glare; qualitative only</td></tr>
      <tr><td><code>vicomtech-wear</code> {ci("vicomtech_wear")}</td><td>Turning; 2,054 rows, 13 tools</td><td>CC&nbsp;BY-SA&nbsp;4.0</td><td>Native unconf.</td><td>E14 LOTO label-corruption audit; no images/timestamps</td></tr>
      <tr><td><code>elte-tcm-46k</code> {ci("elte_tcm_46k")}</td><td>Milling/drill; 20 preview JPGs</td><td>CC&nbsp;BY&nbsp;4.0</td><td>Uncalibrated</td><td>0 turning inserts; silhouette masks only; 4/115 deposit tools</td></tr>
      <tr><td><code>nonastreda-hf</code> {ci("nonastreda2025")}</td><td>Milling; 10 tools, 512 rows</td><td>CC&nbsp;BY&nbsp;4.0</td><td>Unit unconf.</td><td>External milling; 71 force-vs-visual label mismatches</td></tr>
    </tbody>
  </table>
  <div class="table-note">Two additional restricted records (KU&nbsp;Leuven MATWI; Zenodo&nbsp;22098899) were documented as inaccessible without authorization. <strong>No audited dataset provides paired before/after deposit-removal optical views of the same turning cutting edge.</strong></div>
</div>

<h3>Appendix C. Unified Data Schema &amp; Leakage Firewall</h3>
<p><code>v3/data/schema.py</code> enforces immutable <code>specimen_id</code> (parent insert/tool), <code>corner_id</code>, explicit calibration flags (<code>calibrated</code>, <code>um_per_px</code>, nullable SI fields preventing fabricated conversions), <code>control_tier</code>, and seven-state outcome codes. Every train/validation/test split invokes <code>assert_no_specimen_leakage()</code> before fitting. Full documentation: <code>v3/data/schema.md</code>.</p>

<h3>Appendix D. Exact Reproduction Commands</h3>
<pre class="code-block">PY=.venv/bin/python
PYTEST=.venv/bin/pytest
$PY v3/stats/control_gate.py &amp;&amp; $PY v3/stats/sample_size.py &amp;&amp; $PY v3/stats/tolerance_sensitivity.py
$PY v3/uncertainty/run_all.py
$PY v3/experiments/e04_registration/make_figures.py
$PY v3/experiments/e05_e07_vision/run_all.py
$PY v3/experiments/e08_e09_e14_sim/run_all.py
$PY v3/experiments/e13_cleaning_rule/cleaning_rule_e13.py
$PYTEST -q v3/stats/test_stats.py v3/uncertainty/test_uncertainty.py
$PYTEST -q v3/experiments/e04_registration/test_e04.py v3/experiments/e05_e07_vision/test_e05_e07.py
$PYTEST -q v3/experiments/e08_e09_e14_sim/test_e08_e09_e14.py v3/experiments/e13_cleaning_rule/test_e13.py</pre>
"""


CSS = """
@page {
  size: A4 portrait;
  margin: 15mm 14.5mm 15mm 14.5mm;
  @top-right {
    content: "CNC Turning Flank-Wear Proposal (V3)";
    font-family: "Helvetica Neue", Arial, sans-serif;
    font-size: 7.2pt;
    color: #64748b;
  }
  @bottom-left {
    content: "Neutral Pre-Submission Copy · Zero Physical Inserts Measured Yet";
    font-family: "Helvetica Neue", Arial, sans-serif;
    font-size: 7pt;
    color: #64748b;
  }
  @bottom-right {
    content: "Page " counter(page) " of " counter(pages);
    font-family: "Helvetica Neue", Arial, sans-serif;
    font-size: 7.4pt;
    font-weight: 600;
    color: #334155;
  }
}
@page :first {
  @top-right { content: ""; }
}

* { box-sizing: border-box; }
body {
  font-family: Georgia, "Times New Roman", serif;
  font-size: 8.65pt;
  line-height: 1.42;
  color: #1e293b;
  margin: 0;
  padding: 0;
  background: #ffffff;
}
a { color: #0f4c81; text-decoration: none; }
a:hover { text-decoration: underline; }
code {
  font-family: "SF Mono", Menlo, Consolas, monospace;
  font-size: 7.5pt;
  background: #f1f5f9;
  padding: 0.5px 2.5px;
  border-radius: 2px;
  color: #0f172a;
}

.doc-header {
  border-top: 4px solid #0f4c81;
  padding-top: 10pt;
  margin-bottom: 10pt;
  border-bottom: 1.2px solid #cbd5e1;
  padding-bottom: 8pt;
}
.doc-kicker {
  font-family: "Helvetica Neue", Arial, sans-serif;
  font-size: 7.6pt;
  font-weight: 700;
  text-transform: uppercase;
  letter-spacing: 0.08em;
  color: #0f4c81;
  margin-bottom: 4pt;
}
h1 {
  font-family: "Helvetica Neue", Arial, sans-serif;
  font-size: 16.5pt;
  line-height: 1.18;
  font-weight: 800;
  color: #0f172a;
  margin: 0 0 4pt 0;
}
.subtitle {
  font-family: Georgia, serif;
  font-size: 10pt;
  font-style: italic;
  color: #334155;
  margin: 0 0 7pt 0;
}
.meta-bar {
  font-family: "Helvetica Neue", Arial, sans-serif;
  font-size: 7.5pt;
  color: #334155;
  display: flex;
  flex-wrap: wrap;
  gap: 10pt;
  margin-bottom: 3pt;
}
.meta-note {
  font-family: "Helvetica Neue", Arial, sans-serif;
  font-size: 6.9pt;
  color: #64748b;
  font-style: italic;
}

h2 {
  font-family: "Helvetica Neue", Arial, sans-serif;
  font-size: 11pt;
  font-weight: 700;
  color: #0f4c81;
  border-bottom: 1.2px solid #0f4c81;
  padding-bottom: 2pt;
  margin: 12pt 0 5pt 0;
  break-after: avoid;
  page-break-after: avoid;
}
h2 .sec-num { color: #0f172a; margin-right: 3pt; }
h3 {
  font-family: "Helvetica Neue", Arial, sans-serif;
  font-size: 9pt;
  font-weight: 700;
  color: #0f172a;
  margin: 8pt 0 3pt 0;
  break-after: avoid;
  page-break-after: avoid;
}
p { margin: 0 0 4.5pt 0; text-align: justify; hyphens: auto; }
ul { margin: 2pt 0 5pt 0; padding-left: 14pt; }
li { margin-bottom: 2.2pt; text-align: justify; }

.abstract-box {
  background: #f1f5f9;
  border-left: 3.5px solid #0f4c81;
  padding: 8pt 10pt;
  margin: 6pt 0 7pt 0;
  border-radius: 0 4px 4px 0;
  font-size: 8.15pt;
  line-height: 1.38;
}
.abstract-box h2 {
  font-size: 9.2pt;
  margin: 0 0 4pt 0;
  border: none;
  padding: 0;
  text-transform: uppercase;
  letter-spacing: 0.06em;
}
.abstract-box p { margin-bottom: 3.5pt; }
.abstract-box p:last-child { margin-bottom: 0; }

.notice-strip {
  background: #fffbeb;
  border: 0.8px solid #d97706;
  border-radius: 3px;
  padding: 4.5pt 8pt;
  font-family: "Helvetica Neue", Arial, sans-serif;
  font-size: 7.3pt;
  color: #78350f;
  margin-bottom: 7pt;
}
.toc-grid {
  display: grid;
  grid-template-columns: 1fr 1fr 1.25fr;
  gap: 8pt;
  background: #f8fafc;
  border: 0.8px solid #cbd5e1;
  border-radius: 3px;
  padding: 5pt 8pt;
  font-family: "Helvetica Neue", Arial, sans-serif;
  font-size: 7pt;
  line-height: 1.35;
  color: #334155;
  margin-bottom: 6pt;
}

.callout {
  padding: 6pt 9pt;
  border-radius: 3px;
  margin: 5pt 0 6pt 0;
  font-size: 8.1pt;
  break-inside: avoid;
  page-break-inside: avoid;
}
.callout .callout-title {
  font-family: "Helvetica Neue", Arial, sans-serif;
  font-size: 7.8pt;
  font-weight: 700;
  text-transform: uppercase;
  letter-spacing: 0.04em;
  margin-bottom: 2pt;
}
.callout p { margin-bottom: 0; }
.callout.safe { background: #e0f2fe; border-left: 3px solid #0369a1; color: #0c4a6e; }
.callout.warn { background: #fef3c7; border-left: 3px solid #b45309; color: #78350f; }
.callout.danger { background: #fef2f2; border-left: 3px solid #991b1b; color: #7f1d1d; }

.eq-block {
  font-family: Georgia, serif;
  font-size: 8.9pt;
  text-align: center;
  background: #f8fafc;
  border: 0.7px solid #e2e8f0;
  border-radius: 3px;
  padding: 4.5pt 8pt;
  margin: 4pt 0 5pt 0;
  break-inside: avoid;
}

.table-wrap {
  margin: 6pt 0 7pt 0;
  break-inside: avoid;
  page-break-inside: avoid;
}
.table-caption {
  font-family: "Helvetica Neue", Arial, sans-serif;
  font-size: 7.6pt;
  font-weight: 700;
  color: #0f172a;
  margin-bottom: 2.5pt;
  text-align: left;
}
table {
  width: 100%;
  border-collapse: collapse;
  font-family: "Helvetica Neue", Arial, sans-serif;
  font-size: 7pt;
  line-height: 1.28;
  table-layout: fixed;
}
table.compact { font-size: 6.45pt; line-height: 1.25; }
thead { display: table-header-group; }
th {
  background: #0f4c81;
  color: #ffffff;
  font-weight: 700;
  text-align: left;
  padding: 3pt 3.5pt;
  border: 0.5px solid #0f4c81;
  vertical-align: bottom;
}
td {
  padding: 2.4pt 3.5pt;
  border-bottom: 0.5px solid #cbd5e1;
  vertical-align: top;
  word-wrap: break-word;
  overflow-wrap: break-word;
}
tbody tr:nth-child(even) { background: #f8fafc; }
tr.highlight-row td { background: #e0f2fe !important; border-top: 0.9px solid #0369a1; border-bottom: 0.9px solid #0369a1; }
table.num-table th, table.num-table td { text-align: right; }
table.num-table th:first-child, table.num-table td:first-child { text-align: left; }
.table-note, .small-note {
  font-family: "Helvetica Neue", Arial, sans-serif;
  font-size: 6.6pt;
  color: #475569;
  margin-top: 2.5pt;
  font-style: italic;
}

.fig-block {
  margin: 5pt 0 7pt 0;
  text-align: center;
  break-inside: avoid;
  page-break-inside: avoid;
}
.fig-block img {
  max-width: 100%;
  height: auto;
  border: 0.5px solid #cbd5e1;
  border-radius: 2px;
  display: block;
  margin: 0 auto;
}
figcaption {
  font-family: "Helvetica Neue", Arial, sans-serif;
  font-size: 6.8pt;
  line-height: 1.3;
  color: #334155;
  text-align: justify;
  margin-top: 2.5pt;
}
.fig-pair {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 7pt;
  margin: 5pt 0 7pt 0;
  break-inside: avoid;
  page-break-inside: avoid;
}
.fig-trio {
  display: grid;
  grid-template-columns: 1fr 1fr 1fr;
  gap: 5pt;
  margin: 5pt 0 7pt 0;
  break-inside: avoid;
  page-break-inside: avoid;
}
.fig-pair figure, .fig-trio figure { margin: 0; text-align: center; }
.fig-pair img, .fig-trio img {
  width: 100%;
  height: auto;
  border: 0.5px solid #cbd5e1;
  border-radius: 2px;
  display: block;
}

.sop-grid {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 3pt 8pt;
  background: #f8fafc;
  border: 0.7px solid #cbd5e1;
  border-radius: 3px;
  padding: 5pt 8pt;
  font-family: "Helvetica Neue", Arial, sans-serif;
  font-size: 6.9pt;
  line-height: 1.3;
  margin: 4pt 0 6pt 0;
  break-inside: avoid;
}

.cite { color: #0f4c81; font-weight: 500; }
.ref-list {
  list-style: none;
  padding: 0;
  margin: 2pt 0 0 0;
  font-size: 6.45pt;
  line-height: 1.24;
  column-count: 2;
  column-gap: 11pt;
}
.ref-list li {
  display: flex;
  gap: 3.5pt;
  margin-bottom: 1.8pt;
  break-inside: avoid;
  text-align: left;
}
.ref-num {
  min-width: 17pt;
  font-family: "Helvetica Neue", Arial, sans-serif;
  font-weight: 700;
  color: #0f4c81;
  font-size: 6.2pt;
}
.ref-body { flex: 1; }

.code-block {
  font-family: "SF Mono", Menlo, Consolas, monospace;
  font-size: 6.7pt;
  line-height: 1.35;
  background: #0f172a;
  color: #e2e8f0;
  padding: 6pt 8pt;
  border-radius: 3px;
  overflow-x: hidden;
  white-space: pre-wrap;
  word-break: break-all;
  break-inside: avoid;
}
.page-break { break-before: page; page-break-before: always; }
"""


def main() -> None:
    bib = parse_bibtex(BIB_PATH)
    cites = CitationManager(bib)
    body = build_body(cites)

    # Render IEEE references AFTER all citations (incl. Appendices) are registered!
    body = body.replace("<!--REFERENCES_PLACEHOLDER-->", cites.render_references_html())

    # Strip any stray LaTeX non-breaking dot-space escapes (e.g., "opt. ")
    body = body.replace(".\\ ", ".&nbsp;")

    # Verify all referenced images exist on disk
    img_srcs = re.findall(r'<img[^>]+src="([^"]+)"', body)
    missing = [s for s in img_srcs if not (HERE / s).is_file()]
    if missing:
        raise SystemExit(f"Missing image assets: {missing}")

    doc = f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <title>{html.escape(TITLE)}</title>
  <style>{CSS}</style>
</head>
<body>
{body}
</body>
</html>
"""
    HTML_PATH.write_text(doc, encoding="utf-8")

    # Render PDF via headless Chrome
    cmd = [
        CHROME,
        "--headless=new",
        "--disable-gpu",
        "--no-pdf-header-footer",
        f"--print-to-pdf={PDF_PATH}",
        HTML_PATH.resolve().as_uri(),
    ]
    proc = subprocess.run(cmd, capture_output=True, text=True)
    if proc.returncode != 0 or not PDF_PATH.is_file():
        raise SystemExit(f"Chrome PDF build failed ({proc.returncode}):\n{proc.stderr}")

    size_mb = PDF_PATH.stat().st_size / (1024 * 1024)
    print(f"HTML: {HTML_PATH} ({HTML_PATH.stat().st_size / 1024:.1f} KB)")
    print(f"PDF:  {PDF_PATH} ({size_mb:.2f} MB)")
    print(f"Figures verified: {len(img_srcs)} (0 missing)")
    print(f"References cited: {len(cites.order)} / {len(bib)} in refs_v3.bib")


if __name__ == "__main__":
    main()
