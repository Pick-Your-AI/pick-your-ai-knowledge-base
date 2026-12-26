# Asset discovery: quickstart

Download: [PDF](Pick-Your-AI-Asset-Discovery-Quickstart.pdf) · [Word](Pick-Your-AI-Asset-Discovery-Quickstart.docx) · [web page](Pick-Your-AI-Asset-Discovery-Quickstart.html) (download and open in a browser)

*From universal-asset-discovery. Original title: Quickstart: Passive Discovery Walkthrough*

This guide walks through the read-only inventory flow of universal-asset-discovery using only synthetic examples: BOINC and Folding@home hosts in three distinct states — **installed**, **absent**, and **unknown**. No real devices, live secrets, or workload opt-in shortcuts are involved anywhere in this guide.

**Passive-only invariant: no workload starts during inventory.** Every collector observes pre-existing sources and never installs, launches, benchmarks, or controls compute. Workload (compute) participation is a separate, explicitly consented opt-in that defaults to OFF (see [workload-consent](https://github.com/Pick-Your-AI/universal-asset-discovery/blob/main/docs/planning/e05/workload-consent.md) and [consent-management](https://github.com/Pick-Your-AI/universal-asset-discovery/blob/main/docs/planning/tenant-device/consent-management.md)).

## 1. The three states

### Folding@home v8.5 (Bastet)

The passive adapter reads the local snapshot at `ws://127.0.0.1:7396/api/websocket` and classifies the client ([client contract](https://github.com/Pick-Your-AI/universal-asset-discovery/blob/main/docs/planning/e05/client.md)):


| Guide state | Sample evidence (synthetic) | Contract state |
| --- | --- | --- |
| installed | daemon installed, running, version 8.5.x, endpoint reachable | `ready` |
| absent | client not installed; no install attempted | `missing` |
| unknown | client present but the endpoint is not reachable; no legacy v7 fallback | `unavailable` |


### BOINC

The passive adapter reads a synthetic `get_host_info` GUI RPC reply ([CPU discovery contract](https://github.com/Pick-Your-AI/universal-asset-discovery/blob/main/docs/planning/e04/cpu.md)):


| Guide state | Sample evidence (synthetic) | Observed result |
| --- | --- | --- |
| installed | `<host_info>` reply with a recognizable vendor/model | CPU model and vendor recorded; `workload_executed` stays `False` |
| absent | no `<host_info>` element in the reply | parse error; treated as absent, no probe attempted |
| unknown | `<host_info>` reply present but with no recognizable fields | all fields stay `None` (unknown), nothing inferred |


## 2. Sample screens (synthetic)

These are the exact sample payloads referenced in the state tables above. They are fabrications for the walkthrough; equivalent fixture-backed cases live under `tests/fixtures/planning/e04/` and `tests/fixtures/planning/e05/`.

### Folding@home — installed


```json
{"installed": true, "running": true, "version": "8.5.7", "reachable": true, "origin_rejected": false}
```


### Folding@home — absent


```json
{"installed": false, "running": false, "version": null, "reachable": false, "origin_rejected": false}
```


### Folding@home — unknown


```json
{"installed": true, "running": true, "version": "8.5.7", "reachable": false, "origin_rejected": false}
```


### BOINC — installed


```xml
<host_info><p_vendor>GenuineIntel</p_vendor><p_model>synthetic-model-01</p_model><p_ncpus>8</p_ncpus></host_info>
```


### BOINC — absent


```xml
<boinc_gui_rpc_reply></boinc_gui_rpc_reply>
```


### BOINC — unknown


```xml
<host_info></host_info>
```


## 3. Replaying the walkthrough (offline)

Run the merged contract tests that pin these states with synthetic fixtures:

```bash
cd <repository-root>
PYTHONDONTWRITEBYTECODE=1 pytest -p no:cacheprovider -q collectors/foldingathome/
PYTHONDONTWRITEBYTECODE=1 pytest -p no:cacheprovider -q collectors/boinc/cpu-discovery/
PYTHONDONTWRITEBYTECODE=1 python3 -B scripts/validation/validate_artifacts.py
```

The discovery pipeline behind these adapters is read-only end to end: `services/ingest/validate/`, `services/ingest/normalize/`, `services/ingest/dedup/`, and `services/ingest/provenance/` transform source payloads into the versioned observation envelope ([schemas/observations/v1.json](https://github.com/Pick-Your-AI/universal-asset-discovery/blob/main/schemas/observations/v1.json)) while preserving raw lineage. Unit-specific records stay in `database/user_data/`; only product-level claims may enter `database/hardware_catalog/` and `database/software_catalog/` ([three collections](https://github.com/Pick-Your-AI/universal-asset-discovery/blob/main/docs/architecture/three-collections.md)).

## 4. Collection opt-out

Collection is consent-scoped and reversible ([consent-management](https://github.com/Pick-Your-AI/universal-asset-discovery/blob/main/docs/planning/tenant-device/consent-management.md)):

1. Passive discovery runs only under an active inventory consent grant.
2. Withdrawal is recorded at a timestamp and denies from that boundary onward.
3. The withdrawn grant record is retained for audit (no hard-delete path).
4. Export and deletion workflows are tenant-scoped and audit-logged.

Compute participation is never implied by inventory consent: an inventory grant never authorizes work execution, and the Folding@home workload opt-in stays `off` until an owner explicitly confirms it.

## 5. Phased availability

Availability follows the [delivery roadmap](https://github.com/Pick-Your-AI/universal-asset-discovery/blob/main/docs/release/roadmap.md):

1. M1 — BOINC and Folding@home passive discovery with zero workload starts.
2. M2 — Fleet and osquery enrolled-host integration.
3. M3 — unified three-collection ingestion with cross-tenant isolation.
4. M4 — mobile and extended platform coverage.
5. M5 — API, dashboard, and consent workflows.
6. M6 — security, deletion/restore drills, and production readiness.

Alpha exercises synthetic and explicitly enrolled nonproduction inventories. Beta tests upgrade and rollback with a controlled cohort. Production follows backup, restore, privacy, and operational readiness evidence.

## 6. Where to go next

- [Threat model](https://github.com/Pick-Your-AI/universal-asset-discovery/blob/main/docs/security/threat-model.md) — trust boundaries and the passive vs workload boundary.
- [Security architecture](https://github.com/Pick-Your-AI/universal-asset-discovery/blob/main/docs/security/architecture.md) — service roles and schema/action matrix.
- [BOINC upstream](https://github.com/Pick-Your-AI/universal-asset-discovery/blob/main/docs/planning/e04/upstream.md) and [Folding@home upstream](https://github.com/Pick-Your-AI/universal-asset-discovery/blob/main/docs/planning/e05/upstream.md) — pinned upstream revisions.

## 7. Fixture UI verification (UAD-E19-WP01-T01-ST01)

All three quickstart state claims (`installed`, `absent`, `unknown`) are pinned against the synthetic fixture UI build with zero real device values and no implied compute run permission ([UAD-E19-WP01-T01-ST01](https://github.com/Pick-Your-AI/universal-asset-discovery/blob/main/prompts/work-items/UAD-E19-WP01-T01-ST01.md)):

- **Fixture build ID:** `uad-fixture-ui-build-synthetic-2026-12-07-r1`
- **Pinned fixture revision:** `f19f10805f71d38f97a3b78b58526a5a980752c9`
- **Verification manifest:** [quickstart-fixture-ui-verification.json](https://github.com/Pick-Your-AI/universal-asset-discovery/blob/main/tests/fixtures/product/e19-wp01-st01/quickstart-fixture-ui-verification.json)
- **Contract test suite:** [test_e19_wp01_st01_quickstart_claims_against_the_fixture.py](https://github.com/Pick-Your-AI/universal-asset-discovery/blob/main/tests/contracts/test_e19_wp01_st01_quickstart_claims_against_the_fixture.py)
- **Boundary guarantee:** Unit-specific observations remain in `user_data` with source payload lineage preserved and unverified fields explicit; passive inventory implies **no run permission** and leaves workload compute opt-in `off` ([passive boundary](https://github.com/Pick-Your-AI/universal-asset-discovery/blob/main/tests/fixtures/planning/e05/passive.json), [workload consent](https://github.com/Pick-Your-AI/universal-asset-discovery/blob/main/tests/fixtures/planning/e05/workload-consent.json)).


| Screenshot ID | Collector | State | Checked screenshot text (synthetic) | Synthetic evidence | Run permission |
| --- | --- | --- | --- | --- | --- |
| `scr-synthetic-fah-installed-01` | `foldingathome` | `installed` | `Folding@home v8.5.7 — installed (contract state: ready) \| Synthetic fixture only; no real device values \| No workload started; compute opt-in OFF (no run permission implied)` | [client.json](https://github.com/Pick-Your-AI/universal-asset-discovery/blob/main/tests/fixtures/planning/e05/client.json), [quickstart-fixture-ui-verification.json](https://github.com/Pick-Your-AI/universal-asset-discovery/blob/main/tests/fixtures/product/e19-wp01-st01/quickstart-fixture-ui-verification.json) | None (`off`, no run permission implied) |
| `scr-synthetic-fah-absent-01` | `foldingathome` | `absent` | `Folding@home — absent (contract state: missing) \| Synthetic fixture only; no real device values \| No install attempted; compute opt-in OFF (no run permission implied)` | [client.json](https://github.com/Pick-Your-AI/universal-asset-discovery/blob/main/tests/fixtures/planning/e05/client.json), [quickstart-fixture-ui-verification.json](https://github.com/Pick-Your-AI/universal-asset-discovery/blob/main/tests/fixtures/product/e19-wp01-st01/quickstart-fixture-ui-verification.json) | None (`off`, no run permission implied) |
| `scr-synthetic-fah-unknown-01` | `foldingathome` | `unknown` | `Folding@home v8.5.7 — unknown (contract state: unavailable) \| Synthetic fixture only; no real device values \| No legacy v7 fallback; compute opt-in OFF (no run permission implied)` | [client.json](https://github.com/Pick-Your-AI/universal-asset-discovery/blob/main/tests/fixtures/planning/e05/client.json), [quickstart-fixture-ui-verification.json](https://github.com/Pick-Your-AI/universal-asset-discovery/blob/main/tests/fixtures/product/e19-wp01-st01/quickstart-fixture-ui-verification.json) | None (`off`, no run permission implied) |
| `scr-synthetic-boinc-installed-01` | `boinc` | `installed` | `BOINC — installed (vendor=Intel, model=synthetic-model-01, logical_processors=8, workload_executed=False) \| Synthetic fixture only; no real device values \| Compute opt-in OFF (no run permission implied)` | [cpu.json](https://github.com/Pick-Your-AI/universal-asset-discovery/blob/main/tests/fixtures/planning/e04/cpu.json), [quickstart-fixture-ui-verification.json](https://github.com/Pick-Your-AI/universal-asset-discovery/blob/main/tests/fixtures/product/e19-wp01-st01/quickstart-fixture-ui-verification.json) | None (`off`, no run permission implied) |
| `scr-synthetic-boinc-absent-01` | `boinc` | `absent` | `BOINC — absent (no <host_info> element; treated as absent, no probe attempted) \| Synthetic fixture only; no real device values \| Compute opt-in OFF (no run permission implied)` | [cpu.json](https://github.com/Pick-Your-AI/universal-asset-discovery/blob/main/tests/fixtures/planning/e04/cpu.json), [quickstart-fixture-ui-verification.json](https://github.com/Pick-Your-AI/universal-asset-discovery/blob/main/tests/fixtures/product/e19-wp01-st01/quickstart-fixture-ui-verification.json) | None (`off`, no run permission implied) |
| `scr-synthetic-boinc-unknown-01` | `boinc` | `unknown` | `BOINC — unknown (vendor=None, model=None, logical_processors=None, workload_executed=False) \| Synthetic fixture only; no real device values \| Nothing inferred; compute opt-in OFF (no run permission implied)` | [cpu.json](https://github.com/Pick-Your-AI/universal-asset-discovery/blob/main/tests/fixtures/planning/e04/cpu.json), [quickstart-fixture-ui-verification.json](https://github.com/Pick-Your-AI/universal-asset-discovery/blob/main/tests/fixtures/product/e19-wp01-st01/quickstart-fixture-ui-verification.json) | None (`off`, no run permission implied) |


```bash
cd <repository-root>
PYTHONPATH=packages PYTHONDONTWRITEBYTECODE=1 pytest -p no:cacheprovider -q tests/contracts/test_e19_wp01_st01_quickstart_claims_against_the_fixture.py docs/product/test_quickstart_walkthrough.py
```

---

Copy of [docs/product/quickstart.md](https://github.com/Pick-Your-AI/universal-asset-discovery/blob/main/docs/product/quickstart.md) in `universal-asset-discovery`, version `8acfb12`. The original is the official version.
