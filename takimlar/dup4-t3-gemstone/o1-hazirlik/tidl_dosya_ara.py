from pathlib import Path

aday = []
for kok in (Path("/usr"), Path("/lib"), Path("/opt"), Path("/home"), Path("/usr/local")):
    if not kok.exists():
        continue
    for p in kok.rglob("*"):
        n = p.name.lower()
        if "tidl" in n or n.startswith("libvx") or "openvx" in n or "c7x" in n:
            aday.append(str(p))
print("tidl_benzeri", len(aday))
for a in aday:
    print(a)
