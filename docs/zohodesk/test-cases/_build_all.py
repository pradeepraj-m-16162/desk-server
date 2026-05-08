"""Run every per-feature test-case builder in this folder.

Usage:
    python3 docs/zohodesk/test-cases/_build_all.py
"""
from __future__ import annotations

import importlib.util
import pathlib
import sys
import time

HERE = pathlib.Path(__file__).resolve().parent

# Order is intentional: features that downstream files reference go first.
BUILDERS = [
    "_build_sla.py",
    "_build_workflows.py",
    "_build_assignment_rules.py",
    "_build_blueprint.py",
    "_build_macros.py",
    "_build_supervisor.py",
    "_build_support_plans.py",
    "_build_schedules.py",
    "_build_skills.py",
    "_build_email_templates.py",
    "_build_business_hours.py",
    "_build_holiday_lists.py",
    "_build_audit_log.py",
    "_build_api.py",
]


def run_builder(path: pathlib.Path) -> int:
    spec = importlib.util.spec_from_file_location(path.stem, path)
    if spec is None or spec.loader is None:
        print(f"FAILED to load {path.name}", file=sys.stderr)
        return 1
    module = importlib.util.module_from_spec(spec)
    sys.modules[path.stem] = module
    spec.loader.exec_module(module)
    if hasattr(module, "main"):
        return int(module.main() or 0)
    print(f"{path.name} has no main()", file=sys.stderr)
    return 1


def main() -> int:
    t0 = time.time()
    print(f"Generating Zoho Desk test workbooks under {HERE}/")
    print("=" * 70)
    failed: list[str] = []
    for name in BUILDERS:
        p = HERE / name
        if not p.exists():
            print(f"SKIP missing: {name}")
            continue
        print(f"\n--- {name} ---")
        rc = run_builder(p)
        if rc != 0:
            failed.append(name)
    print("=" * 70)
    print(f"Done in {time.time()-t0:.1f}s. Failed: {failed or 'none'}")
    return 0 if not failed else 1


if __name__ == "__main__":
    raise SystemExit(main())
