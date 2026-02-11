import argparse
import ast
import re
import sys
from pathlib import Path

ROOT = Path(r"D:\hccvn-runtime\services")
EXCLUDE_DIRS = {".venv", ".venv_phase3", ".venv_phase3_fix", "__pycache__", ".pytest_cache"}
STDLIB = set(sys.stdlib_module_names)
REQ_NAME_RE = re.compile(r"^[A-Za-z0-9_.-]+")

NAME_MAP = {
    "jose": "python-jose",
    "jwt": "pyjwt",
    "pil": "pillow",
    "docx": "python-docx",
    "yaml": "pyyaml",
}


def should_skip(path: Path, exclude_tests: bool) -> bool:
    if any(part in EXCLUDE_DIRS for part in path.parts):
        return True
    if exclude_tests and "tests" in path.parts:
        return True
    return False


def parse_requirements(req_path: Path) -> set[str]:
    names: set[str] = set()
    if not req_path.exists():
        return names
    for line in req_path.read_text(encoding="utf-8").splitlines():
        line = line.strip().lstrip("\ufeff")
        if not line or line.startswith("#"):
            continue
        if line.startswith("-r") or line.startswith("--"):
            continue
        match = REQ_NAME_RE.match(line)
        if not match:
            continue
        name = match.group(0).split("[")[0]
        names.add(name.lower().replace("_", "-"))
    return names


def module_exists(service_root: Path, module: str) -> bool:
    rel = Path(*module.split("."))
    return (service_root / (str(rel) + ".py")).exists() or (service_root / rel / "__init__.py").exists()


def analyze_service(service_dir: Path, exclude_tests: bool, include_dev: bool) -> dict:
    report = {
        "service": service_dir.name,
        "missing_required": [],
        "missing_inits": [],
        "relative_imports_gt1": [],
        "cross_service_imports": [],
        "broken_imports": [],
        "missing_deps": [],
    }

    required = ["app", "tests", "main.py", "requirements.txt", "Dockerfile"]
    for item in required:
        if not (service_dir / item).exists():
            report["missing_required"].append(item)

    py_dirs = set()
    for path in service_dir.rglob("*.py"):
        if should_skip(path, exclude_tests):
            continue
        py_dirs.add(path.parent)

    for d in sorted(py_dirs):
        init_path = d / "__init__.py"
        if not init_path.exists():
            report["missing_inits"].append(str(d.relative_to(service_dir)))

    reqs = parse_requirements(service_dir / "requirements.txt")
    if include_dev:
        reqs |= parse_requirements(service_dir / "requirements-dev.txt")

    external_imports = set()
    service_dirs = [p for p in ROOT.iterdir() if p.is_dir() and not p.name.startswith(".")]
    service_module_names = {svc.name: svc.name.replace("-", "_") for svc in service_dirs}

    for py_file in service_dir.rglob("*.py"):
        if should_skip(py_file, exclude_tests):
            continue
        try:
            tree = ast.parse(py_file.read_text(encoding="utf-8"))
        except Exception:
            continue
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                for alias in node.names:
                    mod = alias.name
                    top = mod.split(".")[0]
                    if top == "app" or module_exists(service_dir, top):
                        pass
                    else:
                        if top not in STDLIB:
                            external_imports.add(top)
                    for svc_name, svc_mod in service_module_names.items():
                        if svc_mod == top and svc_name != service_dir.name:
                            report["cross_service_imports"].append(
                                f"{py_file.relative_to(service_dir)}: import {mod}"
                            )
            elif isinstance(node, ast.ImportFrom):
                module = node.module or ""
                level = node.level or 0
                if level > 1:
                    report["relative_imports_gt1"].append(
                        f"{py_file.relative_to(service_dir)}: from {'.' * level}{module} import ..."
                    )
                if level == 0:
                    top = module.split(".")[0] if module else ""
                    if top:
                        if top == "app" or module_exists(service_dir, top):
                            pass
                        else:
                            if top not in STDLIB:
                                external_imports.add(top)
                    for svc_name, svc_mod in service_module_names.items():
                        if svc_mod == top and svc_name != service_dir.name:
                            report["cross_service_imports"].append(
                                f"{py_file.relative_to(service_dir)}: from {module} import ..."
                            )
                if level == 0 and module.startswith("app."):
                    if not module_exists(service_dir, module):
                        report["broken_imports"].append(
                            f"{py_file.relative_to(service_dir)}: from {module} import ..."
                        )
                if level == 1 and module:
                    rel_dir = py_file.parent.relative_to(service_dir)
                    if rel_dir.parts:
                        rel_module = ".".join(list(rel_dir.parts) + [module])
                        if not module_exists(service_dir, rel_module):
                            report["broken_imports"].append(
                                f"{py_file.relative_to(service_dir)}: from .{module} import ..."
                            )

    for top in sorted(external_imports):
        norm = top.lower().replace("_", "-")
        mapped = NAME_MAP.get(norm)
        if mapped and mapped in reqs:
            continue
        if norm == "starlette" and "fastapi" in reqs:
            continue
        if norm not in reqs:
            report["missing_deps"].append(top)

    for key in [
        "missing_inits",
        "relative_imports_gt1",
        "cross_service_imports",
        "broken_imports",
        "missing_deps",
    ]:
        report[key] = sorted(set(report[key]))

    return report


def main() -> int:
    parser = argparse.ArgumentParser(description="Validate service imports vs requirements.")
    parser.add_argument("--exclude-tests", action="store_true", help="Ignore tests in import scan.")
    parser.add_argument("--include-dev", action="store_true", help="Include requirements-dev.txt.")
    args = parser.parse_args()

    services = [p for p in ROOT.iterdir() if p.is_dir() and not p.name.startswith(".")]
    reports = [analyze_service(svc, args.exclude_tests, args.include_dev) for svc in services]

    for rep in reports:
        print("SERVICE:", rep["service"])
        print("  missing_required:", rep["missing_required"] or ["OK"])
        print("  missing_inits:", rep["missing_inits"] or ["OK"])
        print("  relative_imports_gt1:", rep["relative_imports_gt1"] or ["OK"])
        print("  cross_service_imports:", rep["cross_service_imports"] or ["OK"])
        print("  broken_imports:", rep["broken_imports"] or ["OK"])
        print("  missing_deps:", rep["missing_deps"] or ["OK"])
        print("")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
