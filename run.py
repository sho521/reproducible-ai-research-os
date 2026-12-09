"""Offline-first, bounded CLI for the historical synthetic recovery experiment."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import sys
import tempfile

ROOT = Path(__file__).resolve().parent
SOURCE_SHA = "a8bb72d40b98c192f3145b49f8e699fe5c1de0a7c9c5a436feab94761afff4e9"
MAX_CHECKPOINT_BYTES = 16_384


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def verified_source():
    p = ROOT / "experiments" / "original_experiment.py"
    if sha(p.read_bytes()) != SOURCE_SHA:
        raise ValueError("SOURCE_HASH_MISMATCH")
    if not __debug__:
        raise ValueError("Run without Python optimization: the historical fixture uses assertions.")
    from experiments import original_experiment
    return original_experiment


def read_checkpoint(path, expected):
    if not re.fullmatch(r"[0-9a-f]{64}", expected):
        raise ValueError("Expected a separately verified SHA-256 digest")
    with Path(path).open("rb") as f:
        raw = f.read(MAX_CHECKPOINT_BYTES + 1)
    if len(raw) > MAX_CHECKPOINT_BYTES:
        raise ValueError("CHECKPOINT_TOO_LARGE")
    if sha(raw) != expected:
        raise ValueError("CHECKPOINT_HASH_MISMATCH")
    return raw.decode("utf-8")


def atomic_new(path, raw):
    """Local same-filesystem atomic publish, refusing existing destinations."""
    path = Path(path)
    fd, tmp = tempfile.mkstemp(prefix=".stage-", dir=path.parent)
    try:
        with os.fdopen(fd, "wb") as f:
            f.write(raw)
            f.flush()
            os.fsync(f.fileno())
        # link, unlike replace, cannot silently overwrite a destination.
        os.link(tmp, path)
        dfd = os.open(path.parent, os.O_RDONLY)
        try:
            os.fsync(dfd)
        finally:
            os.close(dfd)
        if path.read_bytes() != raw:
            raise ValueError("READBACK_MISMATCH")
    finally:
        os.unlink(tmp)


def json_bytes(x):
    return (json.dumps(x, sort_keys=True, indent=2, allow_nan=False) + "\n").encode()


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    sub = p.add_subparsers(dest="command", required=True)
    a = sub.add_parser("initial", help="run first 30 steps and publish checkpoint")
    a.add_argument("--out-dir", type=Path, required=True)
    a.add_argument("--device", choices=["cpu", "cuda"], default="cpu")
    b = sub.add_parser("resume", help="verify checkpoint, resume 30 more steps and compare references")
    b.add_argument("--checkpoint", type=Path, required=True)
    b.add_argument("--expected-sha256", required=True)
    b.add_argument("--out-dir", type=Path, required=True)
    b.add_argument("--device", choices=["cpu", "cuda"], default="cpu")
    args = p.parse_args(argv)
    try:
        e = verified_source()
        if args.command == "initial":
            # Exclusive output directory: never reuse an experiment identity implicitly.
            args.out_dir.mkdir(parents=False, exist_ok=False)
            r = e.initial(SOURCE_SHA, args.device)
            raw = r.pop("checkpoint").encode()
            if sha(raw) != r["checkpoint_sha256"]:
                raise ValueError("CHECKPOINT_HASH_MISMATCH")
            atomic_new(args.out_dir / "checkpoint-step30.json", raw)
            atomic_new(args.out_dir / "initial-result.json", json_bytes(r))
        else:
            c = read_checkpoint(args.checkpoint, args.expected_sha256)
            e.restore(c, args.expected_sha256, SOURCE_SHA)
            args.out_dir.mkdir(parents=False, exist_ok=False)
            r = e.resume(c, args.expected_sha256, SOURCE_SHA, args.device)
            atomic_new(args.out_dir / "resume-result.json", json_bytes(r))
        print(json.dumps(r, sort_keys=True, allow_nan=False))
        return 0 if r["status"] in {"CHECKPOINT_READY", "PASS"} else 1
    except (ValueError, AssertionError, OSError, RuntimeError, KeyError, TypeError) as exc:
        print(json.dumps({"status": "BLOCKED", "reason": str(exc) or type(exc).__name__}), file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
