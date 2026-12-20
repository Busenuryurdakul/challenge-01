from pathlib import Path

print("python_surecleri")
for proc in Path("/proc").iterdir():
    if not proc.name.isdigit():
        continue
    try:
        cmd = (proc / "cmdline").read_bytes().replace(b"\x00", b" ").decode("utf-8", "replace").strip()
        status = (proc / "status").read_text(encoding="utf-8", errors="replace")
    except Exception:
        continue
    uid = None
    for satir in status.splitlines():
        if satir.startswith("Uid:"):
            uid = satir.split()[1]
            break
    if uid != "20043":
        continue
    if any(k in cmd for k in ("python", "cpu_perf", "tam_test", "tidl_", "test_cpu", "test_tidl", "onnx")):
        print(proc.name, cmd)
print("bitti")
