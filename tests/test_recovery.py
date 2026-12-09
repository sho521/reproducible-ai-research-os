import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import run
from experiments import original_experiment as e

FIXTURE = ROOT / "benchmarks/checkpoint-step30.json"
EXPECTED = "b644d5a627b38cf26e24857cb5848b5543f6f8e15820f5fa52242ada2421eeb7"


class RecoveryTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.text = FIXTURE.read_text()
        cls.obj = json.loads(cls.text)

    def test_historical_source_and_checkpoint_hashes(self):
        self.assertEqual(run.sha((ROOT / "experiments/original_experiment.py").read_bytes()), run.SOURCE_SHA)
        self.assertEqual(run.sha(FIXTURE.read_bytes()), EXPECTED)
        self.assertEqual(e.restore(self.text, EXPECTED, run.SOURCE_SHA)["next_step"], 30)

    def test_historical_checkpoint_recovery_on_cpu(self):
        r = e.resume(self.text, EXPECTED, run.SOURCE_SHA)
        self.assertEqual(r["status"], "PASS")
        self.assertEqual(len(r["checks"]), 9)
        self.assertTrue(all(r["checks"].values()))

    def test_modified_bytes_rejected(self):
        with self.assertRaises(AssertionError):
            e.restore(self.text + " ", EXPECTED, run.SOURCE_SHA)

    def test_modified_config_rejected_even_with_recomputed_hash(self):
        o = dict(self.obj, config=dict(self.obj["config"], lr=0.5))
        s = e.canonical(o)
        with self.assertRaises(AssertionError):
            e.restore(s, e.digest(s), run.SOURCE_SHA)

    def test_invalid_step_rejected(self):
        o = dict(self.obj, state=dict(self.obj["state"], next_step=29))
        s = e.canonical(o)
        with self.assertRaises(AssertionError):
            e.restore(s, e.digest(s), run.SOURCE_SHA)

    def test_shape_and_nonfinite_state_rejected(self):
        for bad in ([1.0], [float("inf"), 0.0], [True, 0.0]):
            with self.subTest(bad=bad), self.assertRaises(AssertionError):
                e.validate_state(dict(next_step=30, theta=bad, velocity=[0.0,0.0]))

    def test_wrong_source_or_data_rejected(self):
        for k in ("source_sha256", "data_sha256"):
            s = e.canonical(dict(self.obj, **{k:"0"*64}))
            with self.subTest(key=k), self.assertRaises(AssertionError):
                e.restore(s, e.digest(s), run.SOURCE_SHA)

    def test_no_overwrite(self):
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp)/"proof.json"
            run.atomic_new(p, b"original")
            with self.assertRaises(FileExistsError):
                run.atomic_new(p,b"changed")
            self.assertEqual(p.read_bytes(),b"original")

    def test_checkpoint_reader_bounds_and_integrity(self):
        self.assertEqual(run.read_checkpoint(FIXTURE,EXPECTED), self.text)
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp)/"oversize.json"
            p.write_bytes(b"x"*(run.MAX_CHECKPOINT_BYTES+1))
            with self.assertRaises(ValueError):
                run.read_checkpoint(p,run.sha(p.read_bytes()))
        with self.assertRaises(ValueError):
            run.read_checkpoint(FIXTURE,"0"*64)

    def test_separate_process_checkpoint_restore(self):
        with tempfile.TemporaryDirectory() as tmp:
            first = Path(tmp)/"first"
            second = Path(tmp)/"second"
            p = subprocess.run([sys.executable,str(ROOT/"run.py"),"initial","--out-dir",str(first)],capture_output=True,text=True,timeout=60,check=True)
            r = json.loads(p.stdout)
            cp = first/"checkpoint-step30.json"
            self.assertEqual(hashlib.sha256(cp.read_bytes()).hexdigest(),r["checkpoint_sha256"])
            p = subprocess.run([sys.executable,str(ROOT/"run.py"),"resume","--checkpoint",str(cp),"--expected-sha256",r["checkpoint_sha256"],"--out-dir",str(second)],capture_output=True,text=True,timeout=60,check=True)
            out = json.loads(p.stdout)
            self.assertEqual(out["status"],"PASS")
            self.assertEqual(out["max_same_device_state_delta"],0.0)
            self.assertTrue((second/"resume-result.json").is_file())

    def test_optimized_python_refused(self):
        with tempfile.TemporaryDirectory() as tmp:
            p = subprocess.run([sys.executable,"-O",str(ROOT/"run.py"),"initial","--out-dir",str(Path(tmp)/"blocked")],capture_output=True,text=True,timeout=60)
            self.assertNotEqual(p.returncode,0)
            self.assertIn("without Python optimization",p.stderr)

    def test_observed_record_is_consistent(self):
        r=json.loads((ROOT/"benchmarks/observed-colab-t4.json").read_text())
        self.assertEqual(r["source_sha256"],run.SOURCE_SHA)
        self.assertEqual(r["checkpoint_sha256"],EXPECTED)
        self.assertEqual(r["device"],"Tesla T4")
        self.assertEqual(len(r["checks"]),9)
        self.assertTrue(all(r["checks"].values()))
        self.assertLessEqual(r["max_cpu_state_delta"],e.CONFIG["atol"])
        self.assertLess(r["resumed_mse"],e.CONFIG["valid_mse_max"])


if __name__ == "__main__":
    unittest.main()
