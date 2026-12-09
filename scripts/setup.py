"""Bounded local setup; no cloud provisioning, accounts, or system changes."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import platform
import re
import shutil
import subprocess
import sys
import tempfile
import time

ROOT = Path(__file__).resolve().parents[1]
TORCH_VERSION = "2.10.0"
MCP_VERSION = "1.26.0"


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def verify_manifest():
    count = 0
    seen = set()
    for line in (ROOT / "SHA256SUMS").read_text(encoding="utf-8").splitlines():
        expected, rel = line.split("  ", 1)
        p = Path(rel)
        if (not re.fullmatch(r"[0-9a-f]{64}", expected) or p.is_absolute()
                or ".." in p.parts or rel in seen or rel == "SHA256SUMS"):
            raise ValueError("Invalid manifest entry")
        target = ROOT / p
        if (not target.is_file() or not target.resolve().is_relative_to(ROOT)
                or target.is_symlink() or digest(target) != expected):
            raise ValueError("Manifest mismatch: " + rel)
        seen.add(rel)
        count += 1
    required = {"run.py", "experiments/original_experiment.py",
                "scripts/setup.py", "scripts/check_evidence_mcp.py",
                "tests/test_recovery.py", "benchmarks/checkpoint-step30.json",
                "mcp/evidence_server.py"}
    if not required <= seen:
        raise ValueError("Incomplete manifest")
    return count


def host_check(reuse):
    if not __debug__:
        raise ValueError("Use Python without -O")
    if sys.platform not in ("linux", "darwin"):
        raise ValueError("Use a POSIX Linux/macOS host; Windows native is unverified")
    if sys.version_info < (3, 10):
        raise ValueError("Python >=3.10 required")
    if not reuse:
        if sys.implementation.name != "cpython" or not (3, 11) <= sys.version_info[:2] <= (3, 13):
            raise ValueError("Fresh install targets standard CPython 3.11–3.13")
        if sys.platform == "darwin" and (platform.machine() != "arm64" or
                int(platform.mac_ver()[0].split(".")[0]) < 14):
            raise ValueError("Fresh macOS install targets macOS 14+ ARM64")
        if sys.platform == "linux" and platform.machine() not in ("x86_64", "aarch64"):
            raise ValueError("Fresh Linux install targets x86_64/aarch64")
    return {"platform": sys.platform, "architecture": platform.machine(),
            "python": platform.python_version(), "free_bytes": shutil.disk_usage(ROOT).free}


def child_env():
    keep = {"PATH", "HOME", "USERPROFILE", "TMPDIR", "TMP", "TEMP", "LANG",
            "LC_ALL", "LC_CTYPE", "SSL_CERT_FILE", "SSL_CERT_DIR", "SYSTEMROOT"}
    env = {k: v for k, v in os.environ.items() if k in keep}
    env["PYTHONDONTWRITEBYTECODE"] = "1"
    env["PIP_NO_INPUT"] = "1"
    return env


def stage(run_dir, name, command, timeout, report):
    start = time.monotonic()
    log = run_dir / (name + ".log")
    report["stages"][name] = {"status": "STARTED_UNVERIFIED", "log": log.name}
    try:
        result = subprocess.run([str(x) for x in command], cwd=ROOT, env=child_env(),
                                capture_output=True, text=True, timeout=timeout)
        log.write_text(result.stdout + "\n--- stderr ---\n" + result.stderr,
                       encoding="utf-8")
        report["stages"][name].update(exit_code=result.returncode,
                                      seconds=round(time.monotonic() - start, 3))
        if result.returncode:
            report["stages"][name]["status"] = "FAIL"
            raise RuntimeError(name + " failed; inspect its private log")
        report["stages"][name]["status"] = "PASS"
        return result.stdout
    except subprocess.TimeoutExpired:
        report["stages"][name]["status"] = "UNVERIFIED"
        log.write_text("Timeout; do not infer completion from launch.\n", encoding="utf-8")
        raise RuntimeError(name + " timed out; inspect before retrying")


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    mode = p.add_mutually_exclusive_group(required=True)
    mode.add_argument("--plan", action="store_true")
    mode.add_argument("--execute", action="store_true")
    p.add_argument("--with-evidence-mcp", action="store_true")
    p.add_argument("--use-current-python", action="store_true",
                   help="Use existing compatible dependencies without any installs")
    args = p.parse_args(argv)
    report = {"status": "BLOCKED", "setup_version": "0.2",
              "scope": "local_cpu_and_evidence" if args.with_evidence_mcp else "local_cpu",
              "dependency_mode": "reuse" if args.use_current_python else "fresh_venv",
              "stages": {}, "cloud": {"antigravity": "NOT_REQUESTED",
                                       "colab": "NOT_REQUESTED",
                                       "private_tunnel": "NOT_REQUESTED"}}
    run_dir = None
    try:
        report["host"] = host_check(args.use_current_python)
        report["manifest"] = {"status": "PASS", "files": verify_manifest()}
        if args.plan:
            report.update(status="PLAN_ONLY",
                          note="No files or cloud resources created; execute only after approval")
            print(json.dumps(report, indent=2))
            return 0
        if not args.use_current_python and report["host"]["free_bytes"] < 3 * 1024**3:
            raise ValueError("Less than 3 GiB free; do not install")
        root = ROOT / "runs"
        root.mkdir(exist_ok=True)
        if root.is_symlink() or not root.is_dir() or root.resolve().parent != ROOT:
            raise ValueError("Unsafe runs directory")
        run_dir = Path(tempfile.mkdtemp(prefix="setup-", dir=root))
        report["report_path"] = str((run_dir / "setup-report.json").relative_to(ROOT))
        py = Path(sys.executable)
        if not args.use_current_python:
            venv = run_dir / "venv"
            stage(run_dir, "venv", [py, "-m", "venv", venv], 120, report)
            py = venv / "bin/python"
            index = ("https://download.pytorch.org/whl/cpu" if sys.platform == "linux"
                     else "https://pypi.org/simple")
            pip = [py, "-m", "pip", "--isolated", "install", "--disable-pip-version-check",
                   "--only-binary=:all:", "--no-cache-dir"]
            stage(run_dir, "install_torch", pip + ["--index-url", index,
                  "torch==" + TORCH_VERSION], 900, report)
            if args.with_evidence_mcp:
                stage(run_dir, "install_mcp", pip + ["--index-url", "https://pypi.org/simple",
                      "mcp==" + MCP_VERSION], 300, report)
            stage(run_dir, "dependency_check", [py, "-m", "pip", "check"], 90, report)
        info = ("import json, platform, torch, importlib.metadata as m;"
                "print(json.dumps({'python':platform.python_version(),"
                "'torch':str(torch.__version__),'mcp':"
                + ("m.version('mcp')" if args.with_evidence_mcp else "None") + "}))")
        report["versions"] = json.loads(stage(run_dir, "versions", [py, "-c", info], 90, report))
        report["python_executable"] = str(py.relative_to(ROOT)) if not args.use_current_python else "current interpreter"
        stage(run_dir, "cpu_tests", [py, "-m", "unittest", "discover", "-s", "tests", "-v"], 300, report)
        first, resumed = run_dir / "first", run_dir / "resumed"
        initial = json.loads(stage(run_dir, "initial", [py, "run.py", "initial", "--device",
                                      "cpu", "--out-dir", first], 180, report))
        cp = first / "checkpoint-step30.json"
        expected = initial["checkpoint_sha256"]
        if initial["status"] != "CHECKPOINT_READY" or digest(cp) != expected:
            report["stages"]["initial"]["status"] = "FAIL"
            raise ValueError("Initial checkpoint not verified")
        final = json.loads(stage(run_dir, "restore", [py, "run.py", "resume", "--device", "cpu",
                    "--checkpoint", cp, "--expected-sha256", expected, "--out-dir", resumed], 180, report))
        checks = final["checks"]
        if (final["status"] != "PASS" or final["restored_step"] != 30 or final["final_step"] != 60
                or final["checkpoint_sha256"] != expected or len(checks) != 9
                or not all(v is True for v in checks.values())
                or not final["max_cpu_state_delta"] <= 1e-10
                or not final["resumed_mse"] < 0.02):
            report["stages"]["restore"]["status"] = "FAIL"
            raise ValueError("Recovery criteria not met")
        report["recovery"] = {"status": "PASS", "checkpoint_sha256": expected,
                              "restored_step": 30, "final_step": 60,
                              "checks": checks, "mse": final["resumed_mse"],
                              "max_cpu_state_delta": final["max_cpu_state_delta"]}
        if args.with_evidence_mcp:
            receipt = json.loads(stage(run_dir, "evidence_mcp",
                          [py, "scripts/check_evidence_mcp.py"], 90, report))
            if receipt.get("status") != "PASS":
                report["stages"]["evidence_mcp"]["status"] = "FAIL"
                raise ValueError("Evidence MCP failed")
            report["evidence_mcp"] = receipt
        else:
            report["evidence_mcp"] = {"status": "NOT_REQUESTED"}
        report["status"] = "PASS"
    except (OSError, ValueError, RuntimeError, KeyError, TypeError) as exc:
        report["status"] = "FAIL" if run_dir is not None else "BLOCKED"
        report["error"] = str(exc)[:500]
    if run_dir is not None:
        with (run_dir / "setup-report.json").open("x", encoding="utf-8") as out:
            json.dump(report, out, indent=2, allow_nan=False)
            out.write("\n")
    print(json.dumps(report, indent=2, allow_nan=False))
    return 0 if report["status"] == "PASS" else 1


if __name__ == "__main__":
    raise SystemExit(main())
