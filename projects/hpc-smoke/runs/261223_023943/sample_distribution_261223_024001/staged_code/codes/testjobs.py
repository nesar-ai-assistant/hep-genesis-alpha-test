"""Facility-diagnostic kernels: tiny, stdlib-only test jobs.

These exist so users can verify the full dispatch pipeline end-to-end —
stage -> Globus/IRI upload -> scheduler submit -> compute-node run ->
results.json -> artifact fetch-back — without any science dependencies.
They run in seconds on any Python >= 3.9 (no numpy, no pip_deps).
"""

import csv
import platform
import random
import statistics
import time

# The generated runner treats a returned string starting with "Error" as a
# soft failure; dicts are success payloads.

_MAX_N = 10_000_000
_CSV_CAP = 10_000  # rows written to the artifact CSV


def sample_distribution(
    distribution: str = "normal",
    n: int = 100_000,
    seed=None,
    mu: float = 0.0,
    sigma: float = 1.0,
    low: float = 0.0,
    high: float = 1.0,
    rate: float = 1.0,
    write_csv: bool = True,
):
    """Draw ``n`` random samples and return summary statistics.

    Supported distributions: ``normal`` (mu, sigma), ``uniform`` (low, high),
    ``exponential`` (rate). Writes the first 10k samples to ``samples.csv``
    in the job working directory so artifact fetch-back is exercised too.
    """
    started = time.time()
    try:
        n = int(n)
    except (TypeError, ValueError):
        return f"Error: n must be an integer, got {n!r}"
    if not 1 <= n <= _MAX_N:
        return f"Error: n must be between 1 and {_MAX_N}, got {n}"

    rng = random.Random(seed)
    dist = (distribution or "normal").strip().lower()
    if dist == "normal":
        params = {"mu": float(mu), "sigma": float(sigma)}
        draw = lambda: rng.gauss(params["mu"], params["sigma"])  # noqa: E731
    elif dist == "uniform":
        params = {"low": float(low), "high": float(high)}
        draw = lambda: rng.uniform(params["low"], params["high"])  # noqa: E731
    elif dist == "exponential":
        params = {"rate": float(rate)}
        if params["rate"] <= 0:
            return f"Error: rate must be > 0, got {rate}"
        draw = lambda: rng.expovariate(params["rate"])  # noqa: E731
    else:
        return (
            f"Error: unknown distribution {distribution!r}. "
            "Use 'normal', 'uniform', or 'exponential'."
        )

    samples = [draw() for _ in range(n)]

    xs = sorted(samples)

    def pct(p: float) -> float:
        idx = min(n - 1, max(0, round(p / 100 * (n - 1))))
        return xs[idx]

    summary = {
        "count": n,
        "mean": statistics.fmean(xs),
        "stdev": statistics.pstdev(xs),
        "min": xs[0],
        "max": xs[-1],
        "p05": pct(5),
        "p50": pct(50),
        "p95": pct(95),
    }

    artifact = None
    if write_csv:
        artifact = "samples.csv"
        with open(artifact, "w", newline="", encoding="utf-8") as fh:
            writer = csv.writer(fh)
            writer.writerow(["sample"])
            for value in samples[:_CSV_CAP]:
                writer.writerow([value])

    return {
        "status": "success",
        "distribution": dist,
        "params": params,
        "seed": seed,
        "summary": summary,
        "hostname": platform.node(),
        "python": platform.python_version(),
        "elapsed_s": round(time.time() - started, 3),
        "artifact": artifact,
    }
