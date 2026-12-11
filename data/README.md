# Local research data

Only this guide and the empty placeholder are versioned here. Keep real project data local and out of network-service inputs, Git payloads, chat transcripts and automation prompts.

| Local path | Contents |
|---|---|
| `data/raw/<run-id>/` | Original machine signals, images and acquisition manifests |
| `data/meta/<run-id>/` | Private tool, checkpoint, pass, image, timing and calibration records. Use the grains in the [pilot worksheet](../docs/pilot-protocol.md). |
| `data/processed/<run-id>/` | Derived features and local outputs with input IDs and generation steps |
| `data/public/<dataset-id>/` | Optional local cache of public downloads. Save source, licence, version and checksum in the public run record. |

Reference an approved opaque ID for private inputs in a shared record. Keep its mapping, paths, checksums and underlying files with the local data steward. A clean clone can reproduce public and synthetic runs and review a sanitized record of private work. Private reruns require appropriate local access.
