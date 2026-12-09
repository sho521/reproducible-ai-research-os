"""Bounded synthetic acceptance test: deterministic SGD, durable checkpoint, cross-runtime restore.
Only the caller chooses device and passes trusted checkpoint text + verified SHA256.
No network, credentials, mounts, pickle, or runtime provisioning in this module.
"""
import hashlib
import json
import math
import random
import time
import torch

CONFIG = dict(run_id="AIOS-COLAB-E2E-20261209-01", seed=20261209,
              train_n=64, valid_n=16, batch_size=16, steps=60,
              checkpoint_step=30, lr=0.08, momentum=0.5,
              dtype="float64", atol=1e-10, valid_mse_max=0.02,
              algorithm="manual_sgd_momentum_v1")

def canonical(x):
    return json.dumps(x, sort_keys=True, separators=(",", ":"), allow_nan=False)

def digest(text):
    return hashlib.sha256(text.encode("utf-8")).hexdigest()

def dataset():
    # Fixed formula: disjoint train/validation rows; validation never used for updates.
    rows = []
    for i in range(80):
        x = (i % 20 - 9.5) / 10.0 + (i // 20) / 100.0
        noise = (((i * 17 + 3) % 11) - 5) / 100.0
        rows.append([x, 2.0*x + 0.5 + noise])
    return rows[:64], rows[64:]

TRAIN, VALID = dataset()
DATA_SHA = digest(canonical({"train": TRAIN, "valid": VALID}))

def fresh():
    return {"next_step": 0, "theta": [0.0, 0.0], "velocity": [0.0, 0.0]}

def device_info(device):
    if device == "cuda":
        assert torch.cuda.is_available(), "GPU requested but unavailable"
        return torch.cuda.get_device_name(0)
    assert device == "cpu"
    return "CPU"

def train(state, stop, device):
    assert 0 <= state["next_step"] <= stop <= CONFIG["steps"]
    torch.set_num_threads(1)
    torch.use_deterministic_algorithms(True)
    theta = torch.tensor(state["theta"], dtype=torch.float64, device=device)
    velocity = torch.tensor(state["velocity"], dtype=torch.float64, device=device)
    train = torch.tensor(TRAIN, dtype=torch.float64, device=device)
    for step in range(state["next_step"], stop):
        idx = random.Random(CONFIG["seed"] + step).sample(range(CONFIG["train_n"]), CONFIG["batch_size"])
        xy = train[idx]
        x, y = xy[:, 0], xy[:, 1]
        err = theta[0] * x + theta[1] - y
        grad = torch.stack([2.0*(err*x).mean(), 2.0*err.mean()])
        velocity = CONFIG["momentum"] * velocity + grad
        theta = theta - CONFIG["lr"] * velocity
    return {"next_step": stop, "theta": theta.cpu().tolist(), "velocity": velocity.cpu().tolist()}

def mse(state, device):
    v = torch.tensor(VALID, dtype=torch.float64, device=device)
    t = torch.tensor(state["theta"], dtype=torch.float64, device=device)
    return float(((t[0]*v[:,0]+t[1]-v[:,1])**2).mean().item())

def validate_state(state):
    assert set(state) == {"next_step", "theta", "velocity"}
    assert type(state["next_step"]) is int and state["next_step"] == CONFIG["checkpoint_step"]
    for k in ("theta", "velocity"):
        assert isinstance(state[k], list) and len(state[k]) == 2
        assert all(type(v) in (int,float) and math.isfinite(v) for v in state[k])

def initial(source_sha, device="cpu"):
    start=time.monotonic()
    name=device_info(device)
    state=train(fresh(), CONFIG["checkpoint_step"], device)
    checkpoint=canonical({"schema":1,"config":CONFIG,"data_sha256":DATA_SHA,
                          "source_sha256":source_sha,"state":state,
                          "origin_device":name,"torch_version":str(torch.__version__)})
    return {"status":"CHECKPOINT_READY","device":name,"checkpoint":checkpoint,
            "checkpoint_sha256":digest(checkpoint),"checkpoint_step":state["next_step"],
            "initial_mse":mse(fresh(),device),"mid_mse":mse(state,device),
            "seconds":round(time.monotonic()-start,4)}

def restore(checkpoint, expected_sha, source_sha):
    assert digest(checkpoint)==expected_sha, "CHECKPOINT_HASH_MISMATCH"
    obj=json.loads(checkpoint)
    assert set(obj)=={"schema","config","data_sha256","source_sha256","state","origin_device","torch_version"}
    assert obj["schema"]==1 and obj["config"]==CONFIG, "CONFIG_MISMATCH"
    assert obj["data_sha256"]==DATA_SHA and obj["source_sha256"]==source_sha, "SOURCE_OR_DATA_MISMATCH"
    validate_state(obj["state"])
    return obj["state"]

def resume(checkpoint, expected_sha, source_sha, device="cpu"):
    start=time.monotonic()
    name=device_info(device)
    state=restore(checkpoint,expected_sha,source_sha)
    # Must restore exactly the recorded weight, bias, and momentum; do not reconstruct step 30.
    resumed=train(state,CONFIG["steps"],device)
    ref=train(fresh(),CONFIG["steps"],"cpu")
    device_ref=train(fresh(),CONFIG["steps"],device)
    diffs=lambda a,b: max(abs(x-y) for k in ("theta","velocity") for x,y in zip(a[k],b[k]))
    resumed_mse=mse(resumed,device)
    cpu_mse=mse(ref,"cpu")
    device_mse=mse(device_ref,device)
    rejects={}
    for key,bad,sha in [("tampered_hash",checkpoint+" ",expected_sha),
                        ("wrong_config",canonical({**json.loads(checkpoint),"config":{**CONFIG,"lr":0.5}}),None),
                        ("wrong_step",canonical({**json.loads(checkpoint),"state":{**state,"next_step":0}}),None)]:
        try:
            restore(bad,sha or digest(bad),source_sha)
            rejects[key]=False
        except AssertionError:
            rejects[key]=True
    checks={"step_60":resumed["next_step"]==60,"restored_step_30":state["next_step"]==30,
            "cpu_reference":diffs(resumed,ref)<=CONFIG["atol"],
            "same_device_reference":diffs(resumed,device_ref)<=CONFIG["atol"],
            "mse_agreement":max(abs(resumed_mse-cpu_mse),abs(resumed_mse-device_mse))<=CONFIG["atol"],
            "holdout_mse":resumed_mse<CONFIG["valid_mse_max"],**rejects}
    return {"status":"PASS" if all(checks.values()) else "FAIL","device":name,
            "torch_version":str(torch.__version__),"origin_device":json.loads(checkpoint)["origin_device"],
            "restored_step":state["next_step"],"final_step":resumed["next_step"],
            "final_state":resumed,"checkpoint_sha256":expected_sha,"source_sha256":source_sha,
            "data_sha256":DATA_SHA,"resumed_mse":resumed_mse,"cpu_reference_mse":cpu_mse,
            "same_device_reference_mse":device_mse,"max_cpu_state_delta":diffs(resumed,ref),
            "max_same_device_state_delta":diffs(resumed,device_ref),"checks":checks,
            "seconds":round(time.monotonic()-start,4)}
