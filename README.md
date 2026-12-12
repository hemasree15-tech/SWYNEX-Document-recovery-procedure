# SWYNEX-Document-recovery-procedure (Task 4)

Simulated demo web deployment. **All data is synthetic.** No credentials or real accounts.

## Deliverable
`RECOVERY-RUNBOOK.md`: backup, rollback and recovery procedures, with tests.

## Workflow (original -> output)
`input/practice-data.csv` (unchanged) -> copied to a working file in a throwaway sandbox -> `recovery.py` backup / rollback / recover -> `output/validation-results.csv` and `logs/test-log.txt`.

## Run it
```
python3 run_tests.py
```
No installs (Python 3 standard library). The tests build a temporary sandbox folder, run T01-T06 and delete it.

## Assumptions
- Previous task output was not available, so the baseline is the supplied practice data.
- Constraints: component in {storage, network, compute}; environment in {local, preview}; numeric fields are present integers >= 0. Missing values are reported, never replaced.

## Results
6 of 6 tests passed (3 required cases T01-T03, plus rollback T04, recovery T05, corrupt backup T06). During development an early run of T06 failed because of a bug in my test code (it emptied the file before reading it); I fixed the test and re-ran all six.

## Limitations
See section 7 of the runbook: local-only backups, checksum not authentication, inferred allowed values.
