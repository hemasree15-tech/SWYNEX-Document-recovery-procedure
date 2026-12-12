"""Runs backup/rollback/recovery tests in a throwaway sandbox folder. Writes output/validation-results.csv and logs."""
import csv, os, shutil, sys, tempfile
sys.dont_write_bytecode = True
import recovery as R
SRC = os.path.abspath("input/practice-data.csv"); OUT = os.path.abspath("output"); LOGS = os.path.abspath("logs")
sb = tempfile.mkdtemp(prefix="sandbox_"); os.chdir(sb)
def fresh():
    shutil.rmtree("working", ignore_errors=True); shutil.rmtree("backups", ignore_errors=True)
    os.makedirs("working"); shutil.copyfile(SRC, R.WORK)
def edit(old, new):
    t = open(R.WORK).read(); assert old in t; open(R.WORK, "w").write(t.replace(old, new, 1))
res, log = [], []
def rec(i, case, exp, obs, ok, ev):
    res.append((i, case, exp, obs, "PASS" if ok else "FAIL", ev)); log.append(f"{i} {'PASS' if ok else 'FAIL'} | {case} | expected: {exp} | observed: {obs}")
orig = R.sha(SRC)
# T01 normal: backup then restore gives identical file
fresh(); ok1, m1 = R.backup(); os.remove(R.WORK); ok2, m2 = R.recover()
rec("T01","Normal input: backup then recover practice-data.csv (24 records)","backup v1 created (24 records); recovered file SHA-256 equals original",
    f"{m1}; {m2}; hash_match={R.sha(R.WORK)==orig}", ok1 and ok2 and R.sha(R.WORK)==orig and "24 records" in m1, "logs/test-log.txt")
# T02 empty input
fresh(); open(R.WORK, "w").close(); ok, m = R.backup()
rec("T02","Missing or empty input: empty working file","backup rejected with 'empty input'; no backup version created",
    f"{m}; versions={len(R.manifest())}", (not ok) and "empty input" in m and len(R.manifest())==0, "logs/test-log.txt")
# T03 constraint violation
fresh(); edit("storage,preview,6694,10,30","storage,preview,-5,10,30"); ok, m = R.backup()
rec("T03","Constraint violation: requests=-5 (must be >= 0)","backup rejected naming line 2 and requests; no version created",
    f"{m}; versions={len(R.manifest())}", (not ok) and "line 2" in m and "requests" in m and len(R.manifest())==0, "logs/test-log.txt")
# T04 rollback after a bad change
fresh(); R.backup(); h1 = R.sha(R.WORK)
edit("storage,preview,6694,10,30","storage,preview,6694,10,99"); ok_v2, _ = R.backup(); assert ok_v2
okr, mr = R.rollback(1)
rec("T04","Rollback: undo an edited unit_cost (v2) by returning to v1","working file hash equals v1 hash",
    f"{mr}; versions={len(R.manifest())}; hash_match={R.sha(R.WORK)==h1}", okr and len(R.manifest())==2 and R.sha(R.WORK)==h1, "logs/test-log.txt")
# T05 recovery after deletion
fresh(); R.backup(); h = R.sha(R.WORK); os.remove(R.WORK); okc, mc = R.recover()
rec("T05","Recovery: working file deleted","latest verified backup restored; hash equals original",
    f"{mc}; hash_match={R.sha(R.WORK)==h}", okc and R.sha(R.WORK)==h, "logs/test-log.txt")
# T06 corrupt backup detected
fresh(); R.backup(); h1 = R.sha(R.WORK)
edit("storage,preview,6694,10,30","storage,preview,6694,10,99"); ok_v2, _ = R.backup(); assert ok_v2
with open("backups/v2.csv","a") as f: f.write("tampered\n")
os.remove(R.WORK); okc, mc = R.recover(); okb, mb = R.rollback(2)
rec("T06","Corrupt backup: v2 modified after creation","recover skips v2 and uses v1; rollback to v2 refused (checksum)",
    f"{mc}; {mb}; hash_match_v1={R.sha(R.WORK)==h1}", okc and "v1" in mc and (not okb) and "checksum" in mb and R.sha(R.WORK)==h1, "logs/test-log.txt")
with open(f"{OUT}/validation-results.csv","w",newline="") as f:
    w = csv.writer(f); w.writerow(["test_id","test_case","expected","observed","pass_fail","evidence"]); w.writerows(res)
open(f"{LOGS}/test-log.txt","w").write("\n".join(log)+"\n")
print("\n".join(l[:150] for l in log)); shutil.rmtree(sb, ignore_errors=True)
