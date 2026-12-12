# Recovery Runbook: Demo web deployment data (SYNTHETIC)

Scope: protects the working copy `working/practice-data.csv` (24 records: component, environment, requests, storage_gb, unit_cost). All data is synthetic. Local sandbox only; no real accounts or production systems.

## 1. Roles and tools
- `recovery.py` performs backup, rollback and recovery. Python 3 standard library only.
- `backups/manifest.json` records each version with its SHA-256 and record count.

## 2. Backup procedure
1. Make sure `working/practice-data.csv` holds the data you want to keep.
2. Run `python3 recovery.py backup`.
3. The tool validates first. It **rejects** an empty file, a wrong header, a missing value, an unknown component or environment, and any non-integer or negative number.
4. On success it saves `backups/vN.csv` and records the checksum.
5. Confirm with `python3 recovery.py list`.
**When:** before every change to the working file and after every approved change.

## 3. Rollback procedure (undo a bad change)
Use when the working file exists but the latest change was wrong.
1. Run `python3 recovery.py list` and pick the last good version N.
2. Run `python3 recovery.py rollback N`.
3. The tool checks the backup's checksum. If it fails, the rollback is **refused**.
4. The current file is first saved as `working/pre-restore.csv.bak`, so the rollback itself can be undone.
5. Verify the record count is 24 and the checksum matches the manifest.

## 4. Recovery procedure (file lost or damaged)
Use when the working file is deleted, empty or corrupt.
1. Run `python3 recovery.py recover`.
2. The tool restores the **newest backup that passes its checksum** and skips corrupt ones.
3. If no verified backup exists, it stops with an error. Then rebuild from the original `input/practice-data.csv`.
4. Verify the restored file, then run a new backup.

## 5. Decision table
| Situation | Action |
|---|---|
| Bad edit, file still present | Rollback to last good version |
| File deleted or empty | Recover |
| Latest backup corrupt | Recover (automatically uses the next good version) |
| All backups corrupt or none exist | Rebuild from original input, then back up |
| Backup rejected by validation | Fix the data (do not fill in values silently), then retry |

## 6. Tests (see output/validation-results.csv)
| ID | Case | Result |
|---|---|---|
| T01 | Normal: backup then recover, hash equals original | PASS |
| T02 | Empty input: backup rejected | PASS |
| T03 | requests = -5: backup rejected (line 2) | PASS |
| T04 | Rollback to v1 after an edited v2 | PASS |
| T05 | Recovery after working file deleted | PASS |
| T06 | Corrupt v2: recover uses v1, rollback to v2 refused | PASS |

## 7. Limitations
- Backups live on the same machine; real recovery needs an off-site copy.
- Checksums detect damage, not who changed the data.
- No encryption or access control (synthetic data only).
- Allowed component and environment values are inferred from the sample data.
