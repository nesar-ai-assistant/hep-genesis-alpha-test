"""
Recompute amplitude A and diagnostics for KiDS-1000 shear correlations.

This module implements steps 1-3 of the focused task:

1. Amplitude fit A = (m^T C^-1 d)/(m^T C^-1 m) for theta > 2 arcmin
   with two covariance choices (diagonal jackknife and area-scaled release),
   reporting A, sigma_A, chi2 at A=1 and at best-fit, dof, p-values and
   weight contributors.  It also explains Hartlap-factor singularity for
   the 25-patch jackknife with 105 data points.

2. Negative-signal search: all (bin1,bin2,theta) where measured xi+/xi-
   is negative at >2 sigma.

3. Systematics delta-A: same A calculation for baseline, mbias_off and
   c_off variants for xi+ and xi- with both covariances.

Inputs are CSVs with columns ``bin1, bin2, angbin, x, value, error``
(plus ``npairs`` for measured) and release covariance ``.npy`` matrices
(shape 135x135, ordered as the release CSV).  The measured and release
angbin conventions differ by 1: measured uses 0..8, release uses 1..9.
Physically matched pairs require ``meas_angbin+1 == rel_angbin``; the
module applies this offset by default, yielding 105 points with
theta>2 arcmin (7 angular bins x 15 tomographic pairs).  A strict
``(bin1,bin2,angbin)`` join without offset gives 90 points with
mismatched theta and is documented for completeness.

All paths default to the ``261111_223615`` run that produced the inputs.
Outputs are written exclusively to the ``out`` directory supplied at
runtime.

Data provenance
---------------
Inputs were produced by ``hep_tools.call("measure_shear_correlation",
catalog_fits=..., npatch=25)`` on the 45-tile KiDS-1000 subset
(``kids1000_shearcat_45tiles_81f0d9.fits``, 910305 galaxies) and by
``hep_tools.call("fetch_wl_datavector", dataset="kids_1000",
statistic="xip"/"xim")`` for the release vectors and covariances.  The
``mbias_off`` and ``c_off`` variants were measured with
``apply_m_bias=False`` and ``remove_c=False`` respectively.  The module
can re-run from cached ``data/`` copies; a ``--fetch`` flag is provided
as a stub for offline regeneration (no heavy dependencies required here).

Outputs (to ``--out``)
----------------------
- ``recomputed_A.json`` : structured summary of amplitude fits, Hartlap
  explanation and file provenance.
- ``recomputed_A.csv`` : tabular A results (one row per statistic x
  covariance).
- ``weight_contributors.csv`` : top-10 weight contributors for diagonal
  fits (xi+ and xi-).
- ``negative_signal.csv`` : all negative >2-sigma points.
- ``systematics_deltaA.csv`` : A for baseline/mbias_off/c_off and delta
  vs baseline.

How to run
----------
::

    pip install -e .
    python -m ramp_cosmo_novel.reconcile --out /Users/nramachandra/hep-genesis-testing/projects/ramp-cosmo-novel/runs/261111_230940

With custom paths::

    python -m ramp_cosmo_novel.reconcile --out /tmp/out --measured-xip /path/to/xip_measured.csv ...

"""

from __future__ import annotations

import argparse
import json
import logging
import sys
from pathlib import Path
from typing import Any, Dict, List, Tuple

import numpy as np
import pandas as pd
from scipy.stats import chi2 as chi2_dist

logger = logging.getLogger(__name__)

# ---------------------------------------------------------------------------
# Default input locations (absolute paths from the 261111_223615 run)
# ---------------------------------------------------------------------------

DEFAULT_BASE = Path(
    "/Users/nramachandra/hep-genesis-testing/projects/ramp-cosmo-novel/runs/261111_223615"
)
DEFAULT_MEASURED_XIP = DEFAULT_BASE / "kids1000_shearcat_45tiles_81f0d9_xip_measured.csv"
DEFAULT_MEASURED_XIM = DEFAULT_BASE / "kids1000_shearcat_45tiles_81f0d9_xim_measured.csv"
DEFAULT_RELEASE_XIP = DEFAULT_BASE / "kids_1000_xip.csv"
DEFAULT_RELEASE_XIM = DEFAULT_BASE / "kids_1000_xim.csv"
DEFAULT_COV_XIP = DEFAULT_BASE / "kids_1000_xip_cov.npy"
DEFAULT_COV_XIM = DEFAULT_BASE / "kids_1000_xim_cov.npy"
DEFAULT_CATALOG_FITS = DEFAULT_BASE / "kids1000_shearcat_45tiles_81f0d9.fits"
DEFAULT_MBIAS_OFF_XIP = DEFAULT_BASE / "mbias_off/kids1000_shearcat_45tiles_81f0d9_xip_measured.csv"
DEFAULT_MBIAS_OFF_XIM = DEFAULT_BASE / "mbias_off/kids1000_shearcat_45tiles_81f0d9_xim_measured.csv"
DEFAULT_C_OFF_XIP = DEFAULT_BASE / "c_off/kids1000_shearcat_45tiles_81f0d9_xip_measured.csv"
DEFAULT_C_OFF_XIM = DEFAULT_BASE / "c_off/kids1000_shearcat_45tiles_81f0d9_xim_measured.csv"

# Area scaling for release covariance (effective areas in deg^2)
RELEASE_AREA = 777.4
SUBSET_AREA = 39.36
AREA_SCALE = RELEASE_AREA / SUBSET_AREA  # 19.747...

# Number of jackknife patches used in measurement (from xipm_measured.json)
NPATCH = 25

# Output file names
OUTPUT_JSON = "recomputed_A.json"
OUTPUT_CSV = "recomputed_A.csv"
OUTPUT_WEIGHTS = "weight_contributors.csv"
OUTPUT_NEGATIVE = "negative_signal.csv"
OUTPUT_SYST = "systematics_deltaA.csv"


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------


def _resolve(p: str | Path | None, default: Path) -> Path:
    """Return Path(p) if p given else default."""
    if p is None:
        return default
    return Path(p)


def load_csv(path: Path) -> pd.DataFrame:
    """
    Load a xi CSV with columns bin1, bin2, angbin, x, value, error.

    Parameters
    ----------
    path : Path
        CSV file to load.

    Returns
    -------
    DataFrame
        Parsed table.
    """
    if not Path(path).is_file():
        raise FileNotFoundError(f"CSV not found: {path}")
    df = pd.read_csv(path)
    return df


def match_and_filter(
    meas_df: pd.DataFrame,
    rel_df: pd.DataFrame,
    rel_cov: np.ndarray,
    theta_cut: float = 2.0,
    apply_angbin_offset: bool = True,
) -> Tuple[pd.DataFrame, np.ndarray, List[int], Dict[str, Any]]:
    """
    Match measured and release vectors and filter to theta > cut.

    The measured files use angbin 0..8, release uses 1..9. With
    ``apply_angbin_offset=True`` (default, physically correct) the
    measured angbin is incremented by 1 before the join, yielding
    N=105 points with x>2 (7 angular bins x 15 pairs). With False,
    an exact (bin1,bin2,angbin) join gives 90 points with mismatched
    theta.

    Parameters
    ----------
    meas_df : DataFrame
        Measured table (xip or xim).
    rel_df : DataFrame
        Release table.
    rel_cov : ndarray
        Full 135x135 release covariance, ordered as rel_df.
    theta_cut : float
        Theta cut in arcmin (x>cut).
    apply_angbin_offset : bool
        If True, shift measured angbin by +1 before merging.

    Returns
    -------
    merged : DataFrame
        Matched and filtered table with columns x_meas, value_meas,
        error_meas, x_rel, value_rel, error_rel etc., sorted by
        (bin1,bin2,angbin).
    C_scaled_sub : ndarray
        Area-scaled release covariance submatrix for the retained
        points (theta>cut), shape (N,N).
    idx : list of int
        Indices of rel_df / rel_cov retained (for provenance).
    meta : dict
        Matching metadata (N, cut, offset flag, etc.).
    """
    # Apply offset if requested
    if apply_angbin_offset:
        meas_shifted = meas_df.copy()
        meas_shifted["angbin"] = meas_shifted["angbin"] + 1
    else:
        meas_shifted = meas_df

    merged = pd.merge(
        meas_shifted,
        rel_df,
        on=["bin1", "bin2", "angbin"],
        suffixes=("_meas", "_rel"),
        how="inner",
    )

    # Filter to theta>cut: require both x_meas>cut and x_rel>cut for safety;
    # for offset case they are essentially identical masks (7 bins each)
    mask = (merged["x_meas"] > theta_cut) & (merged["x_rel"] > theta_cut)
    merged_filt = merged[mask].copy()
    merged_filt = merged_filt.sort_values(["bin1", "bin2", "angbin"]).reset_index(drop=True)

    # Release indices for covariance submatrix: select where rel x>cut
    rel_mask = rel_df["x"] > theta_cut
    idx_arr = np.where(rel_mask.values)[0]
    # For offset case, the ordering of merged_filt should match rel_filt ordering
    rel_filt = rel_df[rel_mask].sort_values(["bin1", "bin2", "angbin"]).reset_index(drop=True)
    # Verify ordering when offset=True; when False the sets differ (90 vs 105) but we still use rel x>cut indices
    # For exact join (no offset) the physically correct covariance would be ambiguous; we document this.

    if apply_angbin_offset:
        # Sanity check that bin triples align
        if len(merged_filt) == len(rel_filt):
            if not (merged_filt[["bin1", "bin2", "angbin"]].values == rel_filt[["bin1", "bin2", "angbin"]].values).all():
                logger.warning("Merged and release ordering mismatch despite offset=True")
        else:
            logger.warning(
                "Merged len %d != release filtered len %d (theta_cut=%.1f)",
                len(merged_filt),
                len(rel_filt),
                theta_cut,
            )

    C_sub = rel_cov[np.ix_(idx_arr, idx_arr)]
    C_scaled_sub = C_sub * AREA_SCALE

    meta = {
        "theta_cut_arcmin": float(theta_cut),
        "apply_angbin_offset": bool(apply_angbin_offset),
        "n_matched_before_cut": int(len(merged)),
        "n_after_cut": int(len(merged_filt)),
        "n_release_total": int(len(rel_df)),
        "n_release_after_cut": int(len(rel_filt)),
        "release_area_deg2": float(RELEASE_AREA),
        "subset_area_deg2": float(SUBSET_AREA),
        "area_scale_factor": float(AREA_SCALE),
        "cov_shape_full": [int(s) for s in rel_cov.shape],
        "cov_shape_filtered": [int(s) for s in C_scaled_sub.shape],
    }
    return merged_filt, C_scaled_sub, idx_arr.tolist(), meta


def compute_amplitude(
    d: np.ndarray,
    m: np.ndarray,
    C: np.ndarray,
) -> Dict[str, Any]:
    """
    Compute optimal amplitude A and diagnostics.

    A = (m^T C^-1 d) / (m^T C^-1 m)
    sigma_A = 1/sqrt(m^T C^-1 m)
    chi2(A=1) = (d-m)^T C^-1 (d-m), dof = N
    chi2(A_best) = (d-A m)^T C^-1 (d-A m), dof = N-1

    Parameters
    ----------
    d : ndarray, shape (N,)
        Measured data vector.
    m : ndarray, shape (N,)
        Model (release) vector.
    C : ndarray, shape (N,N)
        Covariance matrix.

    Returns
    -------
    dict
        Results with A, sigma_A, chi2 values, dof, p-values and
        intermediate quantities.
    """
    # Handle diagonal case efficiently but via generic inversion for consistency
    # Check for singular matrix
    try:
        Cinv = np.linalg.inv(C)
    except np.linalg.LinAlgError as e:
        logger.warning("Covariance inversion failed, using pinv: %s", e)
        Cinv = np.linalg.pinv(C)

    mtCinv_m = float(m @ Cinv @ m)
    mtCinv_d = float(m @ Cinv @ d)

    if mtCinv_m == 0 or not np.isfinite(mtCinv_m):
        logger.warning("m^T C^-1 m = %s, cannot compute A", mtCinv_m)
        A = float("nan")
        sigma_A = float("nan")
    else:
        A = float(mtCinv_d / mtCinv_m)
        sigma_A = float(1.0 / np.sqrt(mtCinv_m)) if mtCinv_m > 0 else float("nan")

    # chi2 at A=1
    resid1 = d - m
    chi2_1 = float(resid1 @ Cinv @ resid1)
    dof_1 = int(len(d))
    p_1 = float(chi2_dist.sf(chi2_1, dof_1))

    # chi2 at best-fit A
    if np.isfinite(A):
        residA = d - A * m
        chi2_A = float(residA @ Cinv @ residA)
    else:
        chi2_A = float("nan")
    dof_A = int(len(d) - 1)
    p_A = float(chi2_dist.sf(chi2_A, dof_A)) if np.isfinite(chi2_A) else float("nan")

    return {
        "A": A,
        "sigma_A": sigma_A,
        "mtCinv_m": float(mtCinv_m),
        "mtCinv_d": float(mtCinv_d),
        "chi2_A1": chi2_1,
        "dof_A1": dof_1,
        "p_A1": p_1,
        "chi2_best": chi2_A,
        "dof_best": dof_A,
        "p_best": p_A,
        "N": int(len(d)),
    }


def compute_weights_diagonal(m: np.ndarray, var: np.ndarray) -> np.ndarray:
    """
    Compute diagonal weight w_i = (m_i^2 / C_ii) / sum_j(m_j^2 / C_jj).

    Parameters
    ----------
    m : ndarray, shape (N,)
        Model vector.
    var : ndarray, shape (N,)
        Diagonal variances C_ii.

    Returns
    -------
    ndarray, shape (N,)
        Normalised weights summing to 1.
    """
    # Avoid division by zero
    safe_var = np.where(var == 0, np.nan, var)
    contrib = (m**2) / safe_var
    contrib = np.where(np.isfinite(contrib), contrib, 0.0)
    total = np.sum(contrib)
    if total == 0:
        return np.zeros_like(contrib)
    return contrib / total


def find_negative_signal(
    meas_df: pd.DataFrame,
    stat_name: str,
    sigma_thresh: float = 2.0,
) -> pd.DataFrame:
    """
    Find points where measured value is negative at >threshold sigma.

    Criterion: value < 0 and |value|/error > sigma_thresh.

    Parameters
    ----------
    meas_df : DataFrame
        Measured table (xip or xim).
    stat_name : str
        Label for statistic ("xip" or "xim").
    sigma_thresh : float
        Sigma threshold (default 2).

    Returns
    -------
    DataFrame
        Subset satisfying criterion, with added columns statistic,
        snr, abs_snr.
    """
    df = meas_df.copy()
    # Compute sigma significance
    df["snr"] = df["value"] / df["error"]
    df["abs_snr"] = df["value"].abs() / df["error"]
    mask = (df["value"] < 0) & (df["abs_snr"] > sigma_thresh)
    neg = df[mask].copy()
    neg["statistic"] = stat_name
    # Sort by significance descending
    neg = neg.sort_values("abs_snr", ascending=False).reset_index(drop=True)
    return neg


def hartlap_explanation(n_patches: int = NPATCH, n_data: int = 105) -> Dict[str, Any]:
    """
    Explain why jackknife covariance with 25 patches and 105 points is singular.

    The Hartlap (2007) debiasing factor for the precision matrix is
    h = (N_p - N_d - 2)/(N_p - 1).  It requires N_p > N_d + 2 for a
    positive factor and N_p > N_d + 1 for invertibility.  With
    N_p=25 and N_d=105 the factor is negative, indicating the sample
    covariance is rank-deficient (rank at most N_p-1=24).

    Parameters
    ----------
    n_patches : int
        Number of jackknife patches.
    n_data : int
        Data vector length.

    Returns
    -------
    dict
        Hartlap numbers and textual explanation.
    """
    n_p = int(n_patches)
    n_d = int(n_data)
    hartlap = (n_p - n_d - 2) / (n_p - 1) if n_p > 1 else float("nan")
    inv_hartlap = 1.0 / hartlap if hartlap != 0 else float("nan")
    rank_max = n_p - 1
    explanation = (
        f"Jackknife covariance with N_p={n_p} patches estimating a "
        f"N_d={n_d} data vector is singular. The sample covariance from "
        f"jackknife resampling has rank at most N_p-1={rank_max} << N_d, "
        f"so the 105x105 matrix is rank-deficient and not invertible. "
        f"The Hartlap debiasing factor for the precision matrix is "
        f"h = (N_p - N_d - 2)/(N_p - 1) = ({n_p}-{n_d}-2)/({n_p}-1) = "
        f"{n_p - n_d - 2}/{n_p-1} = {hartlap:.4f}. A negative Hartlap "
        f"factor signals N_p <= N_d+2, i.e. far too few patches for an "
        f"unbiased precision matrix; formally the inverse would need "
        f"division by a negative number. Valid inference requires "
        f"N_p > N_d + 1 (=> N_p >= {n_d+2} for 105 points) for invertibility "
        f"and N_p >> N_d for a stable estimate (typically N_p >= 2*N_d). "
        f"With only 25 patches a diagonal (shape-noise) or an external "
        f"analytic/simulation covariance (here the KiDS-1000 release covariance "
        f"scaled by area) must be used instead."
    )
    return {
        "n_patches": n_p,
        "n_data": n_d,
        "hartlap_factor": float(hartlap),
        "inverse_hartlap_factor": float(inv_hartlap) if np.isfinite(inv_hartlap) else None,
        "rank_max": int(rank_max),
        "condition_for_invertibility": f"N_p > N_d+1 => N_p >= {n_d+2}",
        "explanation": explanation,
    }


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------


def main(
    out: str | Path = ".",
    measured_xip: str | Path | None = None,
    measured_xim: str | Path | None = None,
    release_xip: str | Path | None = None,
    release_xim: str | Path | None = None,
    cov_xip: str | Path | None = None,
    cov_xim: str | Path | None = None,
    mbias_off_xip: str | Path | None = None,
    mbias_off_xim: str | Path | None = None,
    c_off_xip: str | Path | None = None,
    c_off_xim: str | Path | None = None,
    catalog_fits: str | Path | None = None,
    theta_cut: float = 2.0,
    **kwargs: Any,
) -> Dict[str, Any]:
    """
    Run steps 1-3 recomputing amplitude A and diagnostics.

    Parameters
    ----------
    out : path-like
        Output directory (created if missing).
    measured_xip, measured_xim : path-like, optional
        Measured xi+/- CSVs. Defaults to 261111_223615 absolute paths.
    release_xip, release_xim : path-like, optional
        Release xi+/- CSVs.
    cov_xip, cov_xim : path-like, optional
        Release covariance .npy files.
    mbias_off_xip, mbias_off_xim, c_off_xip, c_off_xim : path-like, optional
        Systematics variant CSVs.
    catalog_fits : path-like, optional
        KiDS-1000 shear catalogue FITS (logged if present, not required).
    theta_cut : float
        Theta cut in arcmin (default 2).

    Returns
    -------
    dict
        JSON-serializable summary of all results (also written to
        ``recomputed_A.json``).
    """
    out_dir = Path(out)
    out_dir.mkdir(parents=True, exist_ok=True)

    logging.basicConfig(level=logging.INFO, format="%(levelname)s: %(message)s", stream=sys.stdout)
    logger.info("Output directory: %s", out_dir.resolve())

    # Resolve inputs
    pkg_data = Path(__file__).resolve().parents[1] / "data"

    def resolve(inp, default: Path, fallback_name: str | None = None) -> Path:
        if inp is not None:
            return Path(inp)
        if default.exists():
            return default
        if fallback_name and (pkg_data / fallback_name).exists():
            return pkg_data / fallback_name
        return default

    meas_xip_path = resolve(measured_xip, DEFAULT_MEASURED_XIP)
    meas_xim_path = resolve(measured_xim, DEFAULT_MEASURED_XIM)
    rel_xip_path = resolve(release_xip, DEFAULT_RELEASE_XIP)
    rel_xim_path = resolve(release_xim, DEFAULT_RELEASE_XIM)
    cov_xip_path = resolve(cov_xip, DEFAULT_COV_XIP)
    cov_xim_path = resolve(cov_xim, DEFAULT_COV_XIM)
    mbias_xip_path = resolve(mbias_off_xip, DEFAULT_MBIAS_OFF_XIP)
    mbias_xim_path = resolve(mbias_off_xim, DEFAULT_MBIAS_OFF_XIM)
    coff_xip_path = resolve(c_off_xip, DEFAULT_C_OFF_XIP)
    coff_xim_path = resolve(c_off_xim, DEFAULT_C_OFF_XIM)
    cat_path = resolve(catalog_fits, DEFAULT_CATALOG_FITS) if catalog_fits is not None or DEFAULT_CATALOG_FITS.exists() else None

    # Log input provenance
    inputs = {
        "measured_xip": str(meas_xip_path),
        "measured_xim": str(meas_xim_path),
        "release_xip": str(rel_xip_path),
        "release_xim": str(rel_xim_path),
        "cov_xip": str(cov_xip_path),
        "cov_xim": str(cov_xim_path),
        "mbias_off_xip": str(mbias_xip_path),
        "mbias_off_xim": str(mbias_xim_path),
        "c_off_xip": str(coff_xip_path),
        "c_off_xim": str(coff_xim_path),
        "catalog_fits": str(cat_path) if cat_path else None,
    }
    for k, v in inputs.items():
        logger.info("Input %s: %s exists=%s", k, v, Path(v).exists() if v else False)

    # Check catalogue FITS exists (informational)
    catalog_info: Dict[str, Any] = {}
    if cat_path and Path(cat_path).is_file():
        try:
            from astropy.io import fits

            with fits.open(cat_path) as hdul:
                nrows = int(hdul[1].header.get("NAXIS2", 0))
                cols = [c.name for c in hdul[1].data.columns] if hdul[1].data is not None else []
                # Try read a few rows for z_b etc. without loading all
                catalog_info = {
                    "path": str(cat_path),
                    "nrows": nrows,
                    "ncols": len(cols),
                    "columns": cols,
                    "exists": True,
                }
                logger.info("Catalog FITS %s: %d rows, columns=%s", cat_path, nrows, cols)
        except Exception as e:
            logger.warning("Failed to inspect catalog FITS %s: %s", cat_path, e)
            catalog_info = {"path": str(cat_path), "exists": True, "error": str(e)}
    else:
        catalog_info = {"path": str(cat_path) if cat_path else None, "exists": False}

    # ------------------------------------------------------------------
    # Load release data
    # ------------------------------------------------------------------
    rel_xip_df = load_csv(rel_xip_path)
    rel_xim_df = load_csv(rel_xim_path)
    cov_xip_arr = np.load(cov_xip_path)
    cov_xim_arr = np.load(cov_xim_path)
    logger.info("Release xip %s: %d rows, cov %s", rel_xip_path, len(rel_xip_df), cov_xip_arr.shape)
    logger.info("Release xim %s: %d rows, cov %s", rel_xim_path, len(rel_xim_df), cov_xim_arr.shape)

    # ------------------------------------------------------------------
    # Step 1: Amplitude fits for baseline (measured xip/xim)
    # ------------------------------------------------------------------
    meas_xip_df = load_csv(meas_xip_path)
    meas_xim_df = load_csv(meas_xim_path)
    logger.info("Measured xip %s: %d rows", meas_xip_path, len(meas_xip_df))
    logger.info("Measured xim %s: %d rows", meas_xim_path, len(meas_xim_df))

    # Match and filter for each stat
    results_step1: List[Dict[str, Any]] = []
    weights_records: List[Dict[str, Any]] = []

    for stat, meas_df, rel_df, cov_arr in [
        ("xip", meas_xip_df, rel_xip_df, cov_xip_arr),
        ("xim", meas_xim_df, rel_xim_df, cov_xim_arr),
    ]:
        merged, C_scaled, idx, meta = match_and_filter(meas_df, rel_df, cov_arr, theta_cut=theta_cut, apply_angbin_offset=True)
        logger.info(
            "[%s] Matched %d -> after theta>%.1f cut N=%d (meta=%s)",
            stat,
            meta["n_matched_before_cut"],
            theta_cut,
            meta["n_after_cut"],
            meta,
        )
        d = merged["value_meas"].values
        m = merged["value_rel"].values
        err_meas = merged["error_meas"].values
        var_meas = err_meas**2

        # (a) diagonal jackknife
        C_diag = np.diag(var_meas)
        res_diag = compute_amplitude(d, m, C_diag)
        res_diag["statistic"] = stat
        res_diag["covariance"] = "diagonal_jackknife"
        res_diag["meta"] = meta
        # Add chi2 details
        logger.info(
            "[%s diagonal] A=%.4f +/- %.4f chi2_A1=%.2f (dof %d p=%.3g) chi2_best=%.2f (dof %d p=%.3g)",
            stat,
            res_diag["A"],
            res_diag["sigma_A"],
            res_diag["chi2_A1"],
            res_diag["dof_A1"],
            res_diag["p_A1"],
            res_diag["chi2_best"],
            res_diag["dof_best"],
            res_diag["p_best"],
        )

        # (b) area-scaled release
        res_scaled = compute_amplitude(d, m, C_scaled)
        res_scaled["statistic"] = stat
        res_scaled["covariance"] = "area_scaled_release"
        res_scaled["meta"] = meta
        logger.info(
            "[%s scaled] A=%.4f +/- %.4f chi2_A1=%.2f (dof %d p=%.3g) chi2_best=%.2f (dof %d p=%.3g) scale=%.3f",
            stat,
            res_scaled["A"],
            res_scaled["sigma_A"],
            res_scaled["chi2_A1"],
            res_scaled["dof_A1"],
            res_scaled["p_A1"],
            res_scaled["chi2_best"],
            res_scaled["dof_best"],
            res_scaled["p_best"],
            AREA_SCALE,
        )

        results_step1.append(res_diag)
        results_step1.append(res_scaled)

        # Weights for diagonal case
        w = compute_weights_diagonal(m, var_meas)
        merged_with_w = merged.copy()
        merged_with_w["weight"] = w
        # Sort by weight descending
        ranked = merged_with_w.sort_values("weight", ascending=False).reset_index(drop=True)
        for rank, (_, row) in enumerate(ranked.head(10).iterrows(), start=1):
            weights_records.append(
                {
                    "statistic": stat,
                    "rank": int(rank),
                    "bin1": int(row["bin1"]),
                    "bin2": int(row["bin2"]),
                    "angbin": int(row["angbin"]),
                    "theta_arcmin": float(row["x_meas"]),
                    "theta_rel_arcmin": float(row["x_rel"]),
                    "m_value": float(row["value_rel"]),
                    "d_value": float(row["value_meas"]),
                    "error_meas": float(row["error_meas"]),
                    "weight": float(row["weight"]),
                    "weight_percent": float(row["weight"] * 100),
                }
            )
        # Log top 3
        logger.info("[%s] Top weight contributors:", stat)
        for rec in weights_records[-10:][:3]:
            logger.info(
                "  rank %d: (%d,%d) angbin %d theta=%.1f' weight=%.3f m=%.2e d=%.2e",
                rec["rank"],
                rec["bin1"],
                rec["bin2"],
                rec["angbin"],
                rec["theta_arcmin"],
                rec["weight"],
                rec["m_value"],
                rec["d_value"],
            )

    # Hartlap explanation (using 105 points, 25 patches)
    hartlap_info = hartlap_explanation(n_patches=NPATCH, n_data=105)
    logger.info("Hartlap explanation: %s", hartlap_info["explanation"])

    # Document alternative matching without offset (for completeness)
    # Compute what exact matching would give (90 points, mismatched theta)
    alt_info: List[Dict[str, Any]] = []
    for stat, meas_df, rel_df, cov_arr in [
        ("xip", meas_xip_df, rel_xip_df, cov_xip_arr),
        ("xim", meas_xim_df, rel_xim_df, cov_xim_arr),
    ]:
        try:
            merged_alt, C_scaled_alt, idx_alt, meta_alt = match_and_filter(
                meas_df, rel_df, cov_arr, theta_cut=theta_cut, apply_angbin_offset=False
            )
            # Compute A for alt (diagonal) just for documentation
            if len(merged_alt) > 0:
                d_alt = merged_alt["value_meas"].values
                m_alt = merged_alt["value_rel"].values
                C_diag_alt = np.diag(merged_alt["error_meas"].values ** 2)
                res_alt = compute_amplitude(d_alt, m_alt, C_diag_alt)
                meta_alt["A_diagonal_alt"] = res_alt["A"]
                meta_alt["sigma_A_diagonal_alt"] = res_alt["sigma_A"]
            alt_info.append({"statistic": stat, "meta": meta_alt})
            logger.info("[%s alt no-offset] N=%d A_diag_alt=%.4f", stat, meta_alt["n_after_cut"], meta_alt.get("A_diagonal_alt"))
        except Exception as e:
            logger.warning("Alt matching failed for %s: %s", stat, e)
            alt_info.append({"statistic": stat, "error": str(e)})

    # ------------------------------------------------------------------
    # Step 2: Negative signal search
    # ------------------------------------------------------------------
    neg_dfs = []
    for stat, meas_df in [("xip", meas_xip_df), ("xim", meas_xim_df)]:
        neg = find_negative_signal(meas_df, stat_name=stat, sigma_thresh=2.0)
        neg_dfs.append(neg)
        logger.info("[%s] Negative >2sigma count: %d", stat, len(neg))
        if len(neg):
            for _, row in neg.iterrows():
                logger.info(
                    "  NEG %s (%d,%d) angbin %d theta=%.2f' value=%.3e err=%.3e snr=%.2f",
                    stat,
                    int(row["bin1"]),
                    int(row["bin2"]),
                    int(row["angbin"]),
                    float(row["x"]),
                    float(row["value"]),
                    float(row["error"]),
                    float(row["snr"]),
                )

    all_neg = pd.concat(neg_dfs, ignore_index=True) if neg_dfs else pd.DataFrame()

    # Also check systematic variants for negative? Task says measured xi+ or xi- is negative – baseline only.
    # We will report baseline only but include statistic column to distinguish.

    # ------------------------------------------------------------------
    # Step 3: Systematics delta-A
    # ------------------------------------------------------------------
    systematics_records: List[Dict[str, Any]] = []

    # Define variants
    variant_files = {
        "baseline": {
            "xip": meas_xip_path,
            "xim": meas_xim_path,
        },
        "mbias_off": {
            "xip": mbias_xip_path,
            "xim": mbias_xim_path,
        },
        "c_off": {
            "xip": coff_xip_path,
            "xim": coff_xim_path,
        },
    }

    # First compute baseline As as reference
    baseline_As: Dict[Tuple[str, str], float] = {}
    for vname, paths in variant_files.items():
        for stat in ["xip", "xim"]:
            meas_path = paths[stat]
            if not Path(meas_path).is_file():
                logger.warning("Variant file missing: %s %s %s", vname, stat, meas_path)
                continue
            meas_df_v = load_csv(Path(meas_path))
            rel_df_v = rel_xip_df if stat == "xip" else rel_xim_df
            cov_v = cov_xip_arr if stat == "xip" else cov_xim_arr
            merged_v, C_scaled_v, idx_v, meta_v = match_and_filter(
                meas_df_v, rel_df_v, cov_v, theta_cut=theta_cut, apply_angbin_offset=True
            )
            d_v = merged_v["value_meas"].values
            m_v = merged_v["value_rel"].values
            C_diag_v = np.diag(merged_v["error_meas"].values ** 2)

            res_diag_v = compute_amplitude(d_v, m_v, C_diag_v)
            res_scaled_v = compute_amplitude(d_v, m_v, C_scaled_v)

            for cov_label, res in [("diagonal_jackknife", res_diag_v), ("area_scaled_release", res_scaled_v)]:
                key = (stat, cov_label)
                if vname == "baseline":
                    baseline_As[key] = res["A"]
                delta = float(res["A"] - baseline_As[key]) if key in baseline_As else float("nan")
                # For baseline itself delta=0
                if vname == "baseline":
                    delta = 0.0
                rec = {
                    "statistic": stat,
                    "variant": vname,
                    "covariance": cov_label,
                    "A": float(res["A"]),
                    "sigma_A": float(res["sigma_A"]),
                    "chi2_A1": float(res["chi2_A1"]),
                    "chi2_best": float(res["chi2_best"]),
                    "dof_A1": int(res["dof_A1"]),
                    "dof_best": int(res["dof_best"]),
                    "p_A1": float(res["p_A1"]),
                    "p_best": float(res["p_best"]),
                    "N": int(res["N"]),
                    "delta_A_vs_baseline": float(delta),
                    "measured_path": str(meas_path),
                }
                systematics_records.append(rec)
                logger.info(
                    "[syst %s %s %s] A=%.4f +/- %.4f delta=%.4f chi2_A1=%.2f p=%.3g",
                    vname,
                    stat,
                    cov_label,
                    rec["A"],
                    rec["sigma_A"],
                    rec["delta_A_vs_baseline"],
                    rec["chi2_A1"],
                    rec["p_A1"],
                )

    # ------------------------------------------------------------------
    # Write outputs
    # ------------------------------------------------------------------

    # 1. recomputed_A.csv and .json
    # Prepare CSV rows
    csv_rows = []
    for r in results_step1:
        csv_rows.append(
            {
                "statistic": r["statistic"],
                "covariance": r["covariance"],
                "theta_cut_arcmin": theta_cut,
                "N_data": r["N"],
                "A": r["A"],
                "sigma_A": r["sigma_A"],
                "chi2_A1": r["chi2_A1"],
                "dof_A1": r["dof_A1"],
                "p_A1": r["p_A1"],
                "chi2_best": r["chi2_best"],
                "dof_best": r["dof_best"],
                "p_best": r["p_best"],
                "mtCinv_m": r["mtCinv_m"],
                "mtCinv_d": r["mtCinv_d"],
                "area_scale_factor": AREA_SCALE if "scaled" in r["covariance"] else 1.0,
            }
        )
    df_A = pd.DataFrame(csv_rows)
    df_A.to_csv(out_dir / OUTPUT_CSV, index=False)
    logger.info("Wrote %s to %s", OUTPUT_CSV, out_dir / OUTPUT_CSV)

    # JSON summary
    summary: Dict[str, Any] = {
        "inputs": inputs,
        "theta_cut_arcmin": float(theta_cut),
        "area_scaling": {
            "release_area_deg2": float(RELEASE_AREA),
            "subset_area_deg2": float(SUBSET_AREA),
            "scale_factor": float(AREA_SCALE),
            "relation": "C_scaled = C_release * (777.4/39.36)",
        },
        "step1_amplitude": {
            "results": results_step1,
            "hartlap_explanation": hartlap_info,
            "matching_notes": {
                "primary_method": "meas_angbin+1 == rel_angbin, theta>2 arcmin => N=105 (7 bins x 15 pairs)",
                "alternative_strict_match": alt_info,
                "note": "Measured files use 0-indexed angbin (0..8), release uses 1..9. Strict (bin1,bin2,angbin) join without offset gives 90 points with theta-mismatched pairs (3.25' matched to 1.45' etc.) and is not used for reported A.",
            },
        },
        "step2_negative_signal": {
            "n_negative_xip": int(len(neg_dfs[0]) if len(neg_dfs) > 0 else 0),
            "n_negative_xim": int(len(neg_dfs[1]) if len(neg_dfs) > 1 else 0),
            "sigma_threshold": 2.0,
            "criterion": "value < 0 and |value|/error > 2",
        },
        "step3_systematics": {
            "variants": ["baseline", "mbias_off", "c_off"],
            "records": systematics_records,
        },
        "catalog": catalog_info,
        "outputs": {
            "recomputed_A_json": str((out_dir / OUTPUT_JSON).resolve()),
            "recomputed_A_csv": str((out_dir / OUTPUT_CSV).resolve()),
            "weight_contributors_csv": str((out_dir / OUTPUT_WEIGHTS).resolve()),
            "negative_signal_csv": str((out_dir / OUTPUT_NEGATIVE).resolve()),
            "systematics_deltaA_csv": str((out_dir / OUTPUT_SYST).resolve()),
        },
    }

    # JSON-safe conversion for numpy types
    def _json_default(o: Any) -> Any:
        if isinstance(o, (np.integer,)):
            return int(o)
        if isinstance(o, (np.floating,)):
            return float(o)
        if isinstance(o, (np.ndarray,)):
            return o.tolist()
        if isinstance(o, (Path,)):
            return str(o)
        raise TypeError(f"not serializable {type(o)}")

    with open(out_dir / OUTPUT_JSON, "w", encoding="utf-8") as f:
        json.dump(summary, f, indent=2, default=_json_default)
    logger.info("Wrote %s to %s", OUTPUT_JSON, out_dir / OUTPUT_JSON)

    # Weight contributors CSV
    df_w = pd.DataFrame(weights_records)
    # Ensure column order
    weight_cols = ["statistic", "rank", "bin1", "bin2", "angbin", "theta_arcmin", "theta_rel_arcmin", "m_value", "d_value", "error_meas", "weight", "weight_percent"]
    if not df_w.empty:
        df_w = df_w[weight_cols]
    else:
        df_w = pd.DataFrame(columns=weight_cols)
    df_w.to_csv(out_dir / OUTPUT_WEIGHTS, index=False)
    logger.info("Wrote %s to %s (%d rows)", OUTPUT_WEIGHTS, out_dir / OUTPUT_WEIGHTS, len(df_w))

    # Negative signal CSV
    if not all_neg.empty:
        # Select relevant columns and ensure theta column naming
        neg_out_cols = ["statistic", "bin1", "bin2", "angbin", "x", "value", "error", "snr", "abs_snr", "npairs"]
        # Some measured files have npairs, release does not; include if present
        available = [c for c in neg_out_cols if c in all_neg.columns]
        df_neg = all_neg[available].copy()
        # Rename x to theta_arcmin for clarity but keep original too
        df_neg = df_neg.rename(columns={"x": "theta_arcmin"})
    else:
        # Create empty with expected columns
        df_neg = pd.DataFrame(columns=["statistic", "bin1", "bin2", "angbin", "theta_arcmin", "value", "error", "snr", "abs_snr", "npairs"])
    df_neg.to_csv(out_dir / OUTPUT_NEGATIVE, index=False)
    logger.info("Wrote %s to %s (%d rows)", OUTPUT_NEGATIVE, out_dir / OUTPUT_NEGATIVE, len(df_neg))

    # Systematics deltaA CSV
    df_syst = pd.DataFrame(systematics_records)
    # Order columns
    syst_cols = ["statistic", "variant", "covariance", "A", "sigma_A", "delta_A_vs_baseline", "chi2_A1", "dof_A1", "p_A1", "chi2_best", "dof_best", "p_best", "N", "measured_path"]
    if not df_syst.empty:
        df_syst = df_syst[syst_cols]
    df_syst.to_csv(out_dir / OUTPUT_SYST, index=False)
    logger.info("Wrote %s to %s (%d rows)", OUTPUT_SYST, out_dir / OUTPUT_SYST, len(df_syst))

    # Print summary to stdout
    print("\n=== RECOMPUTED AMPLITUDE SUMMARY ===")
    for r in results_step1:
        print(
            f"{r['statistic']} {r['covariance']}: A={r['A']:.4f} +/- {r['sigma_A']:.4f} "
            f"chi2_A1={r['chi2_A1']:.2f}/{r['dof_A1']} p={r['p_A1']:.3g} "
            f"chi2_best={r['chi2_best']:.2f}/{r['dof_best']} p={r['p_best']:.3g}"
        )
    print(f"\nHartlap factor (N_p=25, N_d=105): {hartlap_info['hartlap_factor']:.4f} -> singular")
    print(f"Negative >2sigma: xip={len(neg_dfs[0]) if neg_dfs else 0}, xim={len(neg_dfs[1]) if len(neg_dfs)>1 else 0}")
    print("Systematics delta-A:")
    for rec in systematics_records:
        print(
            f"  {rec['variant']} {rec['statistic']} {rec['covariance']}: A={rec['A']:.4f} dA={rec['delta_A_vs_baseline']:.4f}"
        )
    print(f"\nOutputs written to {out_dir.resolve()}")

    return summary


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Recompute amplitude A and diagnostics for KiDS-1000 shear correlations (steps 1-3).")
    parser.add_argument("--out", type=str, default="outputs", help="Output directory (default: outputs)")
    parser.add_argument("--measured-xip", type=str, default=None, help="Path to measured xi+ CSV")
    parser.add_argument("--measured-xim", type=str, default=None, help="Path to measured xi- CSV")
    parser.add_argument("--release-xip", type=str, default=None, help="Path to release xi+ CSV")
    parser.add_argument("--release-xim", type=str, default=None, help="Path to release xi- CSV")
    parser.add_argument("--cov-xip", type=str, default=None, help="Path to release xi+ covariance .npy")
    parser.add_argument("--cov-xim", type=str, default=None, help="Path to release xi- covariance .npy")
    parser.add_argument("--mbias-off-xip", type=str, default=None, help="Path to mbias_off xi+ CSV")
    parser.add_argument("--mbias-off-xim", type=str, default=None, help="Path to mbias_off xi- CSV")
    parser.add_argument("--c-off-xip", type=str, default=None, help="Path to c_off xi+ CSV")
    parser.add_argument("--c-off-xim", type=str, default=None, help="Path to c_off xi- CSV")
    parser.add_argument("--catalog-fits", type=str, default=None, help="Path to catalogue FITS")
    parser.add_argument("--theta-cut", type=float, default=2.0, help="Theta cut in arcmin (default 2)")
    parser.add_argument("--fetch", action="store_true", help="If set, try to regenerate inputs via hep_tools (not needed for this task)")
    args = parser.parse_args()

    if args.fetch:
        # Stub: this task's inputs are already present in the run dir; fetch is not required.
        # If hep_tools is available, we could call fetch_wl_datavector and measure_shear_correlation,
        # but that requires heavy operations and is intentionally omitted for fast steps.
        logger.warning("--fetch requested but not implemented for this fast task; using existing files")

    result = main(
        out=args.out,
        measured_xip=args.measured_xip,
        measured_xim=args.measured_xim,
        release_xip=args.release_xip,
        release_xim=args.release_xim,
        cov_xip=args.cov_xip,
        cov_xim=args.cov_xim,
        mbias_off_xip=args.mbias_off_xip,
        mbias_off_xim=args.mbias_off_xim,
        c_off_xip=args.c_off_xip,
        c_off_xim=args.c_off_xim,
        catalog_fits=args.catalog_fits,
        theta_cut=args.theta_cut,
    )
    # Also print JSON summary for harness
    print(json.dumps(result, indent=2, default=lambda o: float(o) if isinstance(o, np.floating) else str(o) if isinstance(o, Path) else None))
