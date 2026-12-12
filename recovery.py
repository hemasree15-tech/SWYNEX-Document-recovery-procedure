"""Task 4: backup / rollback / recovery tool. Local sandbox, stdlib only, synthetic data.
Usage: python3 recovery.py backup|rollback <n>|recover|list   (run inside a folder with working/ and backups/)"""
import csv, hashlib, io, json, os, shutil, sys

FIELDS = ["component", "environment", "requests", "storage_gb", "unit_cost"]
COMPONENTS = {"storage", "network", "compute"}; ENVS = {"local", "preview"}
WORK = "working/practice-data.csv"; BK = "backups"; MAN = f"{BK}/manifest.json"

def sha(path): return hashlib.sha256(open(path, "rb").read()).hexdigest()

def validate(text):
    """Documented constraints. Missing values are errors, never replaced."""
    if not text.strip(): return 0, ["empty input"]
    rd = csv.DictReader(io.StringIO(text))
    if rd.fieldnames != FIELDS: return 0, [f"header mismatch: {rd.fieldnames}"]
    errs, n = [], 0
    for i, r in enumerate(rd, start=2):
        n += 1
        if r["component"] not in COMPONENTS: errs.append(f"line {i}: bad component '{r['component']}'")
        if r["environment"] not in ENVS: errs.append(f"line {i}: bad environment '{r['environment']}'")
        for f in FIELDS[2:]:
            v = (r[f] or "").strip()
            if not v: errs.append(f"line {i}: {f} is missing"); continue
            try:
                if int(v) < 0: errs.append(f"line {i}: {f}={v} violates constraint >= 0")
            except ValueError: errs.append(f"line {i}: {f}='{v}' is not an integer")
    if n == 0: errs.append("no data rows")
    return n, errs

def manifest():
    return json.load(open(MAN)) if os.path.exists(MAN) else []

def backup():
    """Validate working file, then store as next version with SHA-256."""
    if not os.path.exists(WORK): return False, "working file missing; nothing to back up"
    n, errs = validate(open(WORK).read())
    if errs: return False, "backup rejected: " + "; ".join(errs)
    os.makedirs(BK, exist_ok=True); m = manifest(); v = len(m) + 1
    dst = f"{BK}/v{v}.csv"; shutil.copyfile(WORK, dst)
    m.append({"version": v, "file": dst, "sha256": sha(dst), "records": n}); json.dump(m, open(MAN, "w"), indent=2)
    return True, f"backup v{v} created ({n} records)"

def verified(entry): return os.path.exists(entry["file"]) and sha(entry["file"]) == entry["sha256"]

def restore(entry):
    os.makedirs("working", exist_ok=True)
    if os.path.exists(WORK): shutil.copyfile(WORK, "working/pre-restore.csv.bak")  # safety copy
    shutil.copyfile(entry["file"], WORK)

def rollback(version):
    """Roll the working file back to a chosen backup version after checksum check."""
    m = {e["version"]: e for e in manifest()}
    if version not in m: return False, f"rollback failed: version {version} not found"
    if not verified(m[version]): return False, f"rollback refused: v{version} failed checksum (corrupt)"
    restore(m[version]); return True, f"rolled back to v{version}"

def recover():
    """Restore the newest backup that passes its checksum; skip corrupt ones."""
    for e in sorted(manifest(), key=lambda e: -e["version"]):
        if verified(e): restore(e); return True, f"recovered from v{e['version']}"
    return False, "recovery failed: no verified backup available"

if __name__ == "__main__":
    c = sys.argv[1] if len(sys.argv) > 1 else "list"
    ok, msg = {"backup": backup, "recover": recover}.get(c, lambda: (True, json.dumps(manifest(), indent=1)))() if c != "rollback" else rollback(int(sys.argv[2]))
    print(msg); sys.exit(0 if ok else 1)
