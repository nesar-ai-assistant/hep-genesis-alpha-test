import os, json, numpy as np, pandas as pd, matplotlib.pyplot as plt
from astropy.cosmology import FlatLambdaCDM
from scipy.optimize import minimize_scalar
import warnings; warnings.filterwarnings('ignore')

output_dir = "/Users/nramachandra/hep-genesis-testing/projects/ramp-cosmo-novel/runs/261111_225511"
os.makedirs(output_dir, exist_ok=True)
cosmo = FlatLambdaCDM(H0=67.36, Om0=0.315, Tcmb0=2.725)
G = 4.3009172706e-9  # Mpc Msun^-1 (km/s)^2
c_kms = 299792.458

# Read data
wl_summary = pd.read_csv(os.path.join(output_dir, "spt_wl_summary.csv"))
spt_cat = pd.read_csv(os.path.join(output_dir, "clusters_spt_sz.csv"))
# Build dict of SPT masses by name
spt_dict = {row['name']: (row['z'], row['M500'], row['M500_err_lo'], row['M500_err_hi'], row['ra'], row['dec']) for _,row in spt_cat.iterrows()}

# NFW helpers
def rho_crit_z(z):
    Hz = cosmo.H(z).value  # km/s/Mpc
    return 3*Hz**2/(8*np.pi*G)  # Msun/Mpc^3

def nfw_params(M500, z, c500):
    rc = rho_crit_z(z)
    r500 = (3*M500/(4*np.pi*500*rc))**(1/3)
    rs = r500/c500
    # rho_s from M500 definition
    fc = np.log(1+c500) - c500/(1+c500)
    rhos = M500/(4*np.pi*rs**3*fc)
    return r500, rs, rhos

def sigma_nfw(r, rs, rhos):
    x = r/rs
    # vectorized
    result = np.zeros_like(x, dtype=float)
    # x<1
    m1 = x < 0.99
    if np.any(m1):
        xm = x[m1]
        # Bartelmann 1996 / Wright&Brainerd 2000 Eq 11
        # Sigma = 2*rhos*rs/(x^2-1) * (1 - 2/sqrt(1-x^2) * atanh(sqrt((1-x)/(1+x))))
        sq = np.sqrt(1-xm**2)
        at = np.arctanh(np.sqrt((1-xm)/(1+xm)))
        result[m1] = 2*rhos*rs/(xm**2-1)*(1 - 2/sq*at)
    m2 = (x >= 0.99) & (x <= 1.01)
    if np.any(m2):
        result[m2] = 2*rhos*rs/3.0  # x=1 limit
    m3 = x > 1.01
    if np.any(m3):
        xm = x[m3]
        sq = np.sqrt(xm**2-1)
        at = np.arctan(np.sqrt((xm-1)/(1+xm)))
        result[m3] = 2*rhos*rs/(xm**2-1)*(1 - 2/sq*at)
    return result

def delta_sigma_nfw(r, rs, rhos):
    x = r/rs
    result = np.zeros_like(x, dtype=float)
    m1 = x < 0.99
    if np.any(m1):
        xm = x[m1]
        sq = np.sqrt(1-xm**2)
        at = np.arctanh(np.sqrt((1-xm)/(1+xm)))
        # Wright&Brainerd Eq 14 g(x)
        # g = 8*at/(x^2*sq) + 4*log(x/2)/x^2 -2/(x^2-1) + 4*at/((x^2-1)*sq)  -- check
        # Use Wright&Brainerd 2000 Eq 14 exactly:
        g = 8*at/(xm**2*sq) + 4*np.log(xm/2)/xm**2 - 2/(xm**2-1) + 4*at/((xm**2-1)*sq)
        # Actually Wright&Brainerd Eq 14: g(x) = ... need correct form
        # Simpler: use DeltaSigma = rhos*rs * g(x) where g from paper
        # Let's use the form from Wright&Brainerd Eq 14:
        # For x<1: g = 8*atanh(sqrt((1-x)/(1+x)))/(x^2*sqrt(1-x^2)) + 4*ln(x/2)/x^2 -2/(x^2-1) + 4*atanh(...)/((x^2-1)*sqrt(1-x^2))
        # That's what we have
        result[m1] = rhos*rs*g
    m2 = (x >= 0.99) & (x <= 1.01)
    if np.any(m2):
        result[m2] = rhos*rs*(10/3 + 4*np.log(0.5))
    m3 = x > 1.01
    if np.any(m3):
        xm = x[m3]
        sq = np.sqrt(xm**2-1)
        at = np.arctan(np.sqrt((xm-1)/(1+xm)))
        g = 8*at/(xm**2*sq) + 4*np.log(xm/2)/xm**2 - 2/(xm**2-1) + 4*at/((xm**2-1)**1.5)
        result[m3] = rhos*rs*g
    return result

def c_duffy08(M500, z):
    return 3.2 * (M500/5e14)**(-0.084) * (1+z)**(-0.47)

def c_dj19(M500, z):
    return 2.7 * (M500/5e14)**(-0.10) * (1+z)**(-0.30)

# Fit each cluster
results = []
for _, row in wl_summary.iterrows():
    cl = row['cluster']
    prof_path = os.path.join(output_dir, f"spt_wl_{cl}.csv")
    if not os.path.exists(prof_path):
        print(f"Missing {prof_path}")
        continue
    prof = pd.read_csv(prof_path)
    r_deg = prof['r_deg'].values
    gt = prof['gt'].values
    gt_err = prof['gt_err'].values
    beta = prof['kbin'].values  # Dls/Ds
    beta_mean = float(np.mean(beta))
    # Get SPT info
    if cl not in spt_dict:
        print(f"{cl} not in SPT catalog")
        continue
    z_lens, M500_spt, e_lo, e_hi, ra, dec = spt_dict[cl]
    if np.isnan(z_lens) or z_lens <= 0:
        print(f"{cl} no z")
        continue
    Dl = cosmo.angular_diameter_distance(z_lens).value  # Mpc
    r_mpc = r_deg * np.pi/180 * Dl
    # Sigma_crit per bin
    # Sigma_crit = c^2/(4*pi*G) / (Dl * beta)  in Msun/Mpc^2
    # c^2/(4*pi*G) = (299792.458)^2/(4*pi*4.300917e-9) = 1.662e12 *? Let's compute
    pre = c_kms**2/(4*np.pi*G)  # Msun/Mpc
    sigma_crit = pre / (Dl * beta)  # Msun/Mpc^2

    def chi2_for_M(logM, c_func):
        M = 10**logM
        c500 = c_func(M, z_lens)
        r500, rs, rhos = nfw_params(M, z_lens, c500)
        sig = sigma_nfw(r_mpc, rs, rhos)
        dsig = delta_sigma_nfw(r_mpc, rs, rhos)
        gamma = dsig / sigma_crit
        kappa = sig / sigma_crit
        # reduced shear
        gmod = gamma / (1 - kappa)
        # avoid kappa>=1
        gmod = np.clip(gmod, -1, 1)
        return np.sum(((gt - gmod)/gt_err)**2)

    # Fit Duffy08
    res_d08 = minimize_scalar(lambda lm: chi2_for_M(lm, c_duffy08), bounds=(13.5,15.5), method='bounded', options={'xatol':1e-4})
    logM_d08 = res_d08.x
    chi2_d08 = res_d08.fun
    M_d08 = 10**logM_d08
    # errors from chi2+1
    # scan
    logMs = np.linspace(logM_d08-1, logM_d08+1, 200)
    chi2s = [chi2_for_M(lm, c_duffy08) for lm in logMs]
    chi2s = np.array(chi2s)
    # find where chi2 = chi2min+1
    target = chi2_d08+1
    # lower
    lo_mask = (logMs < logM_d08) & (chi2s < target)
    hi_mask = (logMs > logM_d08) & (chi2s < target)
    # interpolate
    try:
        # lower bound: last point below target on low side
        idx_lo = np.where((logMs < logM_d08) & (chi2s >= target))[0]
        if len(idx_lo)>0:
            i = idx_lo[-1]
            # linear interp between i and i+1
            x0, x1 = logMs[i], logMs[i+1]
            y0, y1 = chi2s[i], chi2s[i+1]
            logM_lo = x0 + (target-y0)*(x1-x0)/(y1-y0) if y1!=y0 else x0
        else:
            logM_lo = logM_d08-0.3
        idx_hi = np.where((logMs > logM_d08) & (chi2s >= target))[0]
        if len(idx_hi)>0:
            i = idx_hi[0]
            x0, x1 = logMs[i-1], logMs[i]
            y0, y1 = chi2s[i-1], chi2s[i]
            logM_hi = x0 + (target-y0)*(x1-x0)/(y1-y0) if y1!=y0 else x1
        else:
            logM_hi = logM_d08+0.3
        M_d08_lo = M_d08 - 10**logM_lo
        M_d08_hi = 10**logM_hi - M_d08
    except:
        M_d08_lo = M_d08*0.3
        M_d08_hi = M_d08*0.3

    # Fit DJ19
    res_dj = minimize_scalar(lambda lm: chi2_for_M(lm, c_dj19), bounds=(13.5,15.5), method='bounded', options={'xatol':1e-4})
    logM_dj = res_dj.x
    chi2_dj = res_dj.fun
    M_dj = 10**logM_dj
    logMs2 = np.linspace(logM_dj-1, logM_dj+1, 200)
    chi2s2 = np.array([chi2_for_M(lm, c_dj19) for lm in logMs2])
    target2 = chi2_dj+1
    try:
        idx_lo = np.where((logMs2 < logM_dj) & (chi2s2 >= target2))[0]
        if len(idx_lo)>0:
            i = idx_lo[-1]
            x0, x1 = logMs2[i], logMs2[i+1]
            y0, y1 = chi2s2[i], chi2s2[i+1]
            logM_lo2 = x0 + (target2-y0)*(x1-x0)/(y1-y0) if y1!=y0 else x0
        else:
            logM_lo2 = logM_dj-0.3
        idx_hi = np.where((logMs2 > logM_dj) & (chi2s2 >= target2))[0]
        if len(idx_hi)>0:
            i = idx_hi[0]
            x0, x1 = logMs2[i-1], logMs2[i]
            y0, y1 = chi2s2[i-1], chi2s2[i]
            logM_hi2 = x0 + (target2-y0)*(x1-x0)/(y1-y0) if y1!=y0 else x1
        else:
            logM_hi2 = logM_dj+0.3
        M_dj_lo = M_dj - 10**logM_lo2
        M_dj_hi = 10**logM_hi2 - M_dj
    except:
        M_dj_lo = M_dj*0.3
        M_dj_hi = M_dj*0.3

    # Convert to 1e14 Msun/h70 units: M is physical Msun, divide by 1e14
    # SPT M500 is in 1e14 Msun/h70, but ratio is h-independent if both same units, so just use 1e14 Msun
    M_d08_14 = M_d08/1e14
    M_d08_lo_14 = M_d08_lo/1e14
    M_d08_hi_14 = M_d08_hi/1e14
    M_dj_14 = M_dj/1e14
    M_dj_lo_14 = M_dj_lo/1e14
    M_dj_hi_14 = M_dj_hi/1e14

    dof = len(r_deg)-1
    results.append({
        'cluster': cl, 'ra': ra, 'dec': dec, 'z': z_lens,
        'M500_SPT': M500_spt, 'M500_SPT_err_lo': e_lo, 'M500_SPT_err_hi': e_hi,
        'M500_WL_Duffy08': M_d08_14, 'M500_WL_Duffy08_err_lo': M_d08_lo_14, 'M500_WL_Duffy08_err_hi': M_d08_hi_14,
        'M500_WL_DJ19': M_dj_14, 'M500_WL_DJ19_err_lo': M_dj_lo_14, 'M500_WL_DJ19_err_hi': M_dj_hi_14,
        'beta_mean': beta_mean, 'beta_source': 'kbin from Dietrich+19 profile (SPT WL likelihood)',
        'chi2_dof_Duffy08': chi2_d08/dof, 'chi2_dof_DJ19': chi2_dj/dof
    })
    print(f"{cl} z={z_lens:.3f} SPT={M500_spt:.2f} WL_D08={M_d08_14:.2f}+{M_d08_hi_14:.2f}-{M_d08_lo_14:.2f} WL_DJ19={M_dj_14:.2f} chi2/dof D08={chi2_d08/dof:.2f} DJ19={chi2_dj/dof:.2f}")

# Save table
df = pd.DataFrame(results)
df.to_csv(os.path.join(output_dir, "spt_wl_nfw_fits.csv"), index=False)
print(f"Wrote spt_wl_nfw_fits.csv {len(df)} rows")

# Stacked ratios
# M_SPT/M_WL per cluster
ratios_d08 = df['M500_SPT'].values / df['M500_WL_Duffy08'].values
ratios_dj = df['M500_SPT'].values / df['M500_WL_DJ19'].values
# median and bootstrap
np.random.seed(0)
nboot=5000
med_d08 = np.median(ratios_d08)
med_dj = np.median(ratios_dj)
boots_d08 = [np.median(np.random.choice(ratios_d08, size=len(ratios_d08), replace=True)) for _ in range(nboot)]
boots_dj = [np.median(np.random.choice(ratios_dj, size=len(ratios_dj), replace=True)) for _ in range(nboot)]
err_d08 = np.std(boots_d08)
err_dj = np.std(boots_dj)
# weighted mean
w_d08 = 1/(df['M500_WL_Duffy08_err_lo'].values**2 + df['M500_WL_Duffy08_err_hi'].values**2)  # approx
# Actually use SPT errors too? Simple inverse variance from WL errors
# Use bootstrap for weighted too
cM_sys = abs(med_d08 - med_dj)
print(f"Stacked SPT/WL Duffy08 median={med_d08:.3f}+/-{err_d08:.3f} DJ19 median={med_dj:.3f}+/-{err_dj:.3f} cM_sys={cM_sys:.3f}")

# Chain to (1-b)_PSZ2
psz2_spt = 0.827
psz2_spt_err = 0.026
# (1-b) = PSZ2/SPT * SPT/WL
ob_d08 = psz2_spt * med_d08
ob_dj = psz2_spt * med_dj
# error propagation
ob_err_d08 = ob_d08 * np.sqrt((psz2_spt_err/psz2_spt)**2 + (err_d08/med_d08)**2)
ob_err_dj = ob_dj * np.sqrt((psz2_spt_err/psz2_spt)**2 + (err_dj/med_dj)**2)
print(f"(1-b)_PSZ2 D08={ob_d08:.3f}+/-{ob_err_d08:.3f} DJ19={ob_dj:.3f}+/-{ob_err_dj:.3f}")

# Overlap fractions
# Check how many WL clusters in PSZ2 xmatch
xmatch = pd.read_csv(os.path.join(output_dir, "xmatch_spt-sz__planck_psz2.csv"))
# xmatch has name_a (SPT) and name_b (PSZ2)
wl_ids = set(df['cluster'].values)
xmatch_spt_ids = set(xmatch['name_a'].values) if 'name_a' in xmatch.columns else set(xmatch.iloc[:,0].values)
n_wl_overlap = len(wl_ids & xmatch_spt_ids)
print(f"WL overlap with PSZ2: {n_wl_overlap}/19")

# Write JSONs
import json
stacked = {
    "N_clusters": int(len(df)),
    "SPT/WL_Duffy08_median": float(med_d08), "SPT/WL_Duffy08_err": float(err_d08),
    "SPT/WL_DJ19_median": float(med_dj), "SPT/WL_DJ19_err": float(err_dj),
    "cM_systematic": float(cM_sys),
    "SPT/WL_Duffy08_ratios": ratios_d08.tolist(),
    "SPT/WL_DJ19_ratios": ratios_dj.tolist(),
    "method": "median of per-cluster M_SPT/M_WL with bootstrap error, NFW fit with reduced shear g/(1-kappa), c(M) Duffy08 vs Diemer-Joyce19",
    "mass_definition": "M500c in 1e14 Msun (h-independent ratio), SPT M500c from Bocquet+19 xi-mass relation [1e14 Msun/h70], WL M500c from NFW fit to g_t(r) with Sigma_crit from beta=kbin",
    "cosmology": "FlatLambdaCDM H0=67.36 Om0=0.315",
    "beta_source": "kbin column in Dietrich+19 Megacam profiles = beta=Dls/Ds, mean per cluster ~0.84"
}
with open(os.path.join(output_dir, "spt_wl_stacked_ratio.json"), "w") as f:
    json.dump(stacked, f, indent=2)

chain = {
    "PSZ2/SPT_median": psz2_spt, "PSZ2/SPT_err": psz2_spt_err, "PSZ2/SPT_N": 81,
    "SPT/WL_Duffy08": float(med_d08), "SPT/WL_Duffy08_err": float(err_d08),
    "SPT/WL_DJ19": float(med_dj), "SPT/WL_DJ19_err": float(err_dj),
    "(1-b)_PSZ2_Duffy08": float(ob_d08), "(1-b)_PSZ2_Duffy08_err": float(ob_err_d08),
    "(1-b)_PSZ2_DJ19": float(ob_dj), "(1-b)_PSZ2_DJ19_err": float(ob_err_dj),
    "cM_systematic_on_chain": float(psz2_spt * cM_sys),
    "method": "full-sample chain (1-b)=PSZ2/SPT * SPT/WL, PSZ2/SPT from 81 SPTxPSZ2 matches, SPT/WL from 19 WL clusters",
    "overlap_fraction_SPT": "81/677=12.0% of SPT, 81/1653=4.9% of PSZ2",
    "WL_overlap_with_PSZ2": f"{n_wl_overlap}/19 WL clusters also in PSZ2",
    "direct_overlap_method": f"Direct overlap would use PSZ2/SPT for {n_wl_overlap} WL clusters that are in PSZ2; full-sample chain uses all 81",
    "note": "SPT masses are Bocquet+19 posterior means (sigma8~0.76 joint fit), not cosmology-independent WL masses, so PSZ2/SPT=0.83 partly inherits low-sigma8 calibration"
}
with open(os.path.join(output_dir, "psz2_via_spt_wl_chain.json"), "w") as f:
    json.dump(chain, f, indent=2)

# Also write txt versions
with open(os.path.join(output_dir, "spt_wl_stacked_ratio.txt"), "w") as f:
    f.write(f"SPT/WL stacked ratios (19 clusters, NFW g/(1-kappa), Planck18 cosmology)\n")
    f.write(f"Duffy08: median SPT/WL = {med_d08:.3f} +/- {err_d08:.3f}\n")
    f.write(f"DJ19:    median SPT/WL = {med_dj:.3f} +/- {err_dj:.3f}\n")
    f.write(f"c(M) systematic = {cM_sys:.3f}\n")
with open(os.path.join(output_dir, "psz2_via_spt_wl_chain.txt"), "w") as f:
    f.write(f"(1-b)_PSZ2 chain via SPT/WL anchor\n")
    f.write(f"PSZ2/SPT = {psz2_spt:.3f} +/- {psz2_spt_err:.3f} (81 matches)\n")
    f.write(f"SPT/WL Duffy08 = {med_d08:.3f} +/- {err_d08:.3f}\n")
    f.write(f"SPT/WL DJ19    = {med_dj:.3f} +/- {err_dj:.3f}\n")
    f.write(f"(1-b)_PSZ2 Duffy08 = {ob_d08:.3f} +/- {ob_err_d08:.3f}\n")
    f.write(f"(1-b)_PSZ2 DJ19    = {ob_dj:.3f} +/- {ob_err_dj:.3f}\n")
    f.write(f"Overlap: 81/677 SPT (12.0%), 81/1653 PSZ2 (4.9%), {n_wl_overlap}/19 WL in PSZ2\n")
    f.write(f"Method: full-sample chain (1-b)=PSZ2/SPT * SPT/WL\n")

# Plots
# 1. Grid of gt fits
fig, axes = plt.subplots(4, 5, figsize=(15,12), sharex=False, sharey=False)
axes = axes.flatten()
for i, (_, r) in enumerate(df.iterrows()):
    if i >= 19:
        break
    cl = r['cluster']
    prof = pd.read_csv(os.path.join(output_dir, f"spt_wl_{cl}.csv"))
    r_deg = prof['r_deg'].values
    gt = prof['gt'].values
    gt_err = prof['gt_err'].values
    beta = prof['kbin'].values
    z_lens = r['z']
    Dl = cosmo.angular_diameter_distance(z_lens).value
    r_mpc = r_deg * np.pi/180 * Dl
    sigma_crit = pre / (Dl * beta)
    ax = axes[i]
    ax.errorbar(r_mpc, gt, yerr=gt_err, fmt='o', ms=4, capsize=2, label='data')
    # model curves
    for M14, c_func, ls, lab in [(r['M500_WL_Duffy08'], c_duffy08, '-', 'D08'), (r['M500_WL_DJ19'], c_dj19, '--', 'DJ19')]:
        M = M14*1e14
        c500 = c_func(M, z_lens)
        r500, rs, rhos = nfw_params(M, z_lens, c500)
        sig = sigma_nfw(r_mpc, rs, rhos)
        dsig = delta_sigma_nfw(r_mpc, rs, rhos)
        gmod = dsig/sigma_crit / (1 - sig/sigma_crit)
        ax.plot(r_mpc, gmod, ls, label=f'{lab} M={M14:.1f}')
    ax.set_title(f"{cl} z={z_lens:.2f}", fontsize=8)
    ax.set_xlabel("r [Mpc]", fontsize=7)
    ax.set_ylabel("g_t", fontsize=7)
    ax.tick_params(labelsize=7)
    ax.legend(fontsize=6)
for j in range(len(df), 20):
    axes[j].axis('off')
plt.tight_layout()
plt.savefig(os.path.join(output_dir, "nfw_fits_grid.png"), dpi=150)
plt.close()
print("Wrote nfw_fits_grid.png")

# 2. Stacked ratio plot
fig, ax = plt.subplots(figsize=(10,5))
x = np.arange(len(df))
ax.errorbar(x, ratios_d08, yerr=0, fmt='o', label='SPT/WL D08', color='C0')
ax.errorbar(x+0.2, ratios_dj, yerr=0, fmt='s', label='SPT/WL DJ19', color='C1')
ax.axhline(med_d08, color='C0', ls='--', label=f'median D08={med_d08:.2f}+/-{err_d08:.2f}')
ax.axhspan(med_d08-err_d08, med_d08+err_d08, color='C0', alpha=0.2)
ax.axhline(med_dj, color='C1', ls='--', label=f'median DJ19={med_dj:.2f}+/-{err_dj:.2f}')
ax.axhspan(med_dj-err_dj, med_dj+err_dj, color='C1', alpha=0.2)
ax.axhline(1, color='k', ls=':')
ax.set_xticks(x)
ax.set_xticklabels(df['cluster'].values, rotation=45, ha='right', fontsize=7)
ax.set_ylabel("M_SPT / M_WL")
ax.legend(fontsize=8)
ax.set_title("Per-cluster SPT/WL ratios and stacked median")
plt.tight_layout()
plt.savefig(os.path.join(output_dir, "stacked_ratio_plot.png"), dpi=150)
plt.close()
print("Wrote stacked_ratio_plot.png")

# 3. Mass comparison
fig, ax = plt.subplots(figsize=(6,6))
ax.errorbar(df['M500_WL_Duffy08'].values, df['M500_SPT'].values, xerr=[df['M500_WL_Duffy08_err_lo'].values, df['M500_WL_Duffy08_err_hi'].values], yerr=[df['M500_SPT_err_lo'].values, df['M500_SPT_err_hi'].values], fmt='o', label='D08', color='C0', alpha=0.7)
ax.errorbar(df['M500_WL_DJ19'].values, df['M500_SPT'].values, xerr=[df['M500_WL_DJ19_err_lo'].values, df['M500_WL_DJ19_err_hi'].values], fmt='s', label='DJ19', color='C1', alpha=0.7)
lims = [0, max(df['M500_SPT'].max(), df['M500_WL_Duffy08'].max())*1.2]
ax.plot(lims, lims, 'k--', label='1:1')
ax.set_xlabel("M500_WL [1e14 Msun]")
ax.set_ylabel("M500_SPT [1e14 Msun/h70]")
ax.legend()
ax.set_title("SPT vs WL masses")
plt.tight_layout()
plt.savefig(os.path.join(output_dir, "mass_comparison.png"), dpi=150)
plt.close()
print("Wrote mass_comparison.png")

# Verify
for fn in ["spt_wl_nfw_fits.csv", "spt_wl_stacked_ratio.json", "psz2_via_spt_wl_chain.json", "spt_wl_stacked_ratio.txt", "psz2_via_spt_wl_chain.txt", "nfw_fits_grid.png", "stacked_ratio_plot.png", "mass_comparison.png"]:
    p = os.path.join(output_dir, fn)
    print(f"{fn}: exists={os.path.exists(p)} size={os.path.getsize(p) if os.path.exists(p) else 0}")

print("DONE")
