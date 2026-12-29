"""Backup / restore of snowfx-data. Run only while the server is stopped."""
import socket, sys, time, zipfile
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]

def backup(root=ROOT):
    data, out = root / "snowfx-data", root / "backups"
    if not data.is_dir(): raise SystemExit("No data to back up yet.")
    out.mkdir(exist_ok=True)
    dst = out / time.strftime("backup-%Y%m%d-%H%M%S.zip")
    with zipfile.ZipFile(dst, "w", zipfile.ZIP_DEFLATED) as z:
        for f in data.rglob("*"):
            z.write(f, f.relative_to(data))
    print("Saved", dst); return dst

def restore(root=ROOT):
    files = sorted((root / "backups").glob("backup-*.zip"))
    if not files: raise SystemExit("No backup found in the backups folder.")
    data, tmp = root / "snowfx-data", root / ("restore-tmp-%d" % time.time_ns())
    with zipfile.ZipFile(files[-1]) as z:
        if z.testzip() or any(not (tmp / n).resolve().is_relative_to(tmp.resolve()) for n in z.namelist()):
            raise SystemExit("Backup is damaged or unsafe.")
        z.extractall(tmp)
    if data.exists(): data.rename(root / ("snowfx-data-old-%d" % time.time_ns()))
    tmp.rename(data); print("Restored", files[-1].name)

if __name__ == "__main__":
    with socket.socket() as s:
        s.settimeout(1)
        if s.connect_ex(("127.0.0.1", 8000)) == 0: raise SystemExit("Close the program first.")
    {"backup": backup, "restore": restore}[sys.argv[1]]()
