# ExtraDrey CT017 paired optical coverage

## Scope and provenance

The input is the verified CT017_1 public TAR and frozen workbook, restricted to ES003_67 through ES003_77. The release documentation assigns `FF` to the 150× flank view and `FFL` to the 100× flank view. This is a coverage check for an optical agreement pilot on a single turning edge. [Release README](https://tore.tuhh.de/dspace-cris-server/api/core/bitstreams/adf1b408-a9ed-4136-994c-d9b97bdcbcab/content)

## Method and quality checks

The approved design was committed at `a607f8349852bef8790c5c08714136324fa1f089`. Run `python knowledge/reviews/extradrey_ct017_optical.py data/public/extradrey-v1/CT017_1.tar.part`. The audit checked the local archive SHA-256 and TAR tail, verified unique workbook visit IDs, then joined exact time-in-use filename keys at cumulative cut end R and at start Q. Each eligible paired view required exactly one regular path for each magnification. Python 3.12.10 took 3.52 s including the workbook request. No image or heightmap members were opened.

## Results

All **11 distinct end-time keys** from 60 to 360 s in 30 s increments had one `FF` and one `FFL` image. All 11 end-time keys had both documented flank heightmap paths and zero matching masks. All 11 start-time keys from 30 to 330 s also had the paired image paths. Ten start and end times overlap, with twelve distinct image times across both conventions. Filename availability alone cannot resolve which timestamp belongs to an experimental wear label. [Observation file](optical-observations.json)

## Decision and next action

**Positive · advance.** The checked release supports assembling a single-edge panel with paired magnifications. Verify scale, orientation, shared flank region and label timing before measurements. Use independent calibrated reads and report the paired estimates by visit with an explicit setup and annotation uncertainty. Keep the eleven observations clustered under CT017 and test across additional independent edges before a broader conclusion.
