"""Auto-generated runner for hep-genesis-agent remote dispatch."""
import faulthandler
import json
import os
import sys

# enable(): a crash (SIGSEGV/SIGBUS/SIGABRT/SIGFPE) prints the Python stack
# of every thread before the process dies, instead of a bare "Segmentation
# fault". A kernel that hangs otherwise dies at the walltime without a word
# (Perlmutter 59688480): the watchdog prints the main thread's stack every
# 5 minutes. NOT faulthandler.dump_traceback_later - its C watchdog walks
# other threads' frames without the GIL and segfaulted busy ranks at exactly
# the 5-minute marks (Perlmutter 59774616, 59786274).
faulthandler.enable(all_threads=True)
import threading as _threading
import traceback as _traceback

_WATCHDOG_STOP = _threading.Event()


def _watchdog(period=300):
    main = _threading.main_thread().ident
    waited = 0
    while not _WATCHDOG_STOP.wait(period):
        waited += period
        frame = sys._current_frames().get(main)
        if frame is None:
            return
        print(f"runner watchdog: still running after {waited // 60} min; main thread at:", file=sys.stderr)
        _traceback.print_stack(frame, file=sys.stderr)
        sys.stderr.flush()


_threading.Thread(target=_watchdog, name="runner-watchdog", daemon=True).start()

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

print("runner: importing codes.testjobs", flush=True)
from codes.testjobs import sample_distribution
print("runner: kernel imported", flush=True)

with open("params.json", encoding="utf-8") as f:
    params = json.load(f)

# numpy is a convenience, not a requirement: a kernel pack with no array deps
# must still run on a facility python that lacks it.
try:
    import numpy as np
except ImportError:
    np = None

if np is not None:
    for key in list(params.keys()):
        val = params[key]
        if isinstance(val, list) and val and isinstance(val[0], (int, float)):
            params[key] = np.array(val)

print(f"Running testjobs.sample_distribution...", flush=True)
result = sample_distribution(distribution=params["distribution"], n=params["n"], seed=params["seed"])
_WATCHDOG_STOP.set()


def serialize(obj):
    if np is not None:
        if isinstance(obj, np.ndarray):
            return obj.tolist()
        if isinstance(obj, np.integer):
            return int(obj)
        if isinstance(obj, np.floating):
            return float(obj)
    if isinstance(obj, dict):
        return {k: serialize(v) for k, v in obj.items()}
    if isinstance(obj, (list, tuple)):
        return [serialize(v) for v in obj]
    # Kernels from other servers commonly return a pydantic model or a Path;
    # both are JSON-hostile and would fail at json.dump AFTER the compute.
    if hasattr(obj, "model_dump"):
        return serialize(obj.model_dump())
    if isinstance(obj, os.PathLike):
        return os.fspath(obj)
    return obj


# Kernel error convention: a failed kernel returns a string starting with
# "Error" (see codes/mcmc.py, which tests the same way). Matching the prefix
# rather than a substring keeps a legitimate result like "relative error 1e-6"
# from being reported as a failed job.
if isinstance(result, str) and result.lstrip().startswith("Error"):
    output = {
        "status": "error",
        "error": result,
        "host": __import__("platform").node(),
    }
else:
    output = {
        "status": "success",
        "result": serialize(result),
        "host": __import__("platform").node(),
    }

with open("results.json", "w", encoding="utf-8") as f:
    json.dump(output, f)

print("Results written to results.json", flush=True)
