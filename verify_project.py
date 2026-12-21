"""Run basic syntax, import, and unit-test verification for ULTRON."""
from __future__ import annotations
import compileall, importlib, pathlib, subprocess, sys
ROOT=pathlib.Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
if not compileall.compile_dir(str(ROOT),quiet=1): raise SystemExit("Python compilation failed.")
errors=[]
for path in ROOT.rglob("*.py"):
    if any(part in {"__pycache__", ".venv"} for part in path.parts): continue
    rel=path.relative_to(ROOT).with_suffix("")
    name=".".join(rel.parts)
    if name=="main": continue
    try: importlib.import_module(name)
    except Exception as exc: errors.append(f"{name}: {type(exc).__name__}: {exc}")
if errors:
    print("\\n".join(errors)); raise SystemExit(1)
result=subprocess.run([sys.executable,"-m","pytest","-q","TESTS"],cwd=ROOT)
raise SystemExit(result.returncode)
