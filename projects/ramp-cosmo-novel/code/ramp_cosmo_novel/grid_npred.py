import sys
sys.path.insert(0, '/Users/nramachandra/hep-genesis-testing/projects/ramp-cosmo-novel/code')
import numpy as np
import pandas as pd
import json
from pathlib import Path
from astropy.cosmology import FlatLambdaCDM
from colossus.cosmology import cosmology as col_cosmo
from scipy.interpolate import interp1d, RegularGridInterpolator
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

from ramp_cosmo_novel.converge_npred import load_completeness, make_completeness_func, compute_Npred

OUTDIR = Path('/Users/nramachandra/hep-genesis-testing/projects/ramp-cosmo-novel/runs/261112_023719')
COMP_CSV = OUTDIR / 'psz2_completeness_q6_MMF3_cosmology.csv'
SEL_JSON = OUTDIR / 'psz2_selfunc_MMF3_cosmology.json'
# fallback
if not COMP_CSV.exists():
    COMP_CSV = Path('/Users/nramachandra/hep-genesis-testing/projects/ramp-cosmo-novel/runs/261111_222446/psz2_completeness_q6_MMF3_cosmology.csv')
    SEL_JSON = Path('/Users/nramachandra/hep-genesis-testing/projects/ramp-cosmo-novel/runs/261111_222446/psz2_selfunc_MMF3_cosmology.json')

# Y* check
Y_STAR = 10**(-0.19)
Y_star_phys = 1e-4 * Y_STAR
print(f"Y_STAR = 10^-0.19 = {Y_STAR:.4f}")
print(f"Y* physical = 1e-4 * Y_STAR = {Y_star_phys:.3e} Mpc^2 = 6.46e-5 Mpc^2")
print(f"Incorrect 2.42e-5 ratio = {Y_star_phys/2.42e-5:.2f}")
print(f"Mass threshold shift factor = {(Y_star_phys/2.42e-5)**(1/1.79):.2f}")

with open(OUTDIR / 'ystar_check.md', 'w') as f:
    f.write(f"# Y* Normalization Check\n\n")
    f.write(f"Planck 2015 XXIV Eq.7: Y* = 10^-0.19 x 1e-4 Mpc^2 = {Y_star_phys:.3e} Mpc^2 = 6.46e-5 Mpc^2\n")
    f.write(f"Incorrect value 2.42e-5 Mpc^2 is factor {Y_star_phys/2.42e-5:.2f} low.\n")
    f.write(f"Mass threshold shift: M ~ Y^(1/1.79), so factor = {Y_star_phys/2.42e-5:.2f}^(1/1.79) = {(Y_star_phys/2.42e-5)**(1/1.79):.2f}x\n")
    f.write(f"At z>0.4, threshold M500 shifts by ~1.7x.\n")

# Load completeness
theta_grid, Y_grid, comp_2d, interp = load_completeness(COMP_CSV, SEL_JSON)
completeness = make_completeness_func(theta_grid, Y_grid, interp)
print(f"Completeness loaded: {theta_grid.shape} theta, {Y_grid.shape} Y")

# Grid definition
one_minus_b_vals = np.array([0.55, 0.60, 0.62, 0.64, 0.65, 0.67, 0.68, 0.70, 0.75, 0.80, 0.834, 0.85, 0.90, 0.95])
sigma8_vals = np.array([0.70, 0.72, 0.74, 0.76, 0.78, 0.80, 0.811, 0.82, 0.84, 0.85])

# Cosmology base
H0_KMS = 67.36
OM0 = 0.315
OB0 = 0.0493
h = 0.6736
NS = 0.9649

results = []
for sigma8 in sigma8_vals:
    # Set colossus cosmology
    try:
        col_cosmo.setCosmology('myCosmo', {'H0': H0_KMS, 'Om0': OM0, 'Ob0': OB0, 'ns': NS, 'sigma8': float(sigma8)})
    except:
        col_cosmo.setCosmology('myCosmo2', {'H0': H0_KMS, 'Om0': OM0, 'Ob0': OB0, 'ns': NS, 'sigma8': float(sigma8)})
    cosmo = FlatLambdaCDM(H0=H0_KMS, Om0=OM0, Ob0=OB0, Tcmb0=2.725)
    for omb in one_minus_b_vals:
        Npred = compute_Npred(float(omb), completeness, cosmo, h=h, N_M=100, N_z=60, sigma_lnY=0.127, with_scatter=True)
        results.append({'one_minus_b': float(omb), 'sigma8': float(sigma8), 'N_pred': float(Npred)})
        print(f"  (1-b)={omb:.3f} sigma8={sigma8:.3f} N_pred={Npred:.1f}")

df = pd.DataFrame(results)
df.to_csv(OUTDIR / 'npred_grid.csv', index=False)
print(f"Grid saved: {len(df)} points")

# Validation at sigma8=0.811
sub = df[df['sigma8']==0.811].sort_values('one_minus_b')
f_omb = interp1d(sub['N_pred'].values, sub['one_minus_b'].values, kind='linear', fill_value='extrapolate')
omb_at_492 = float(f_omb(492))
print(f"Validation: at sigma8=0.811, N=492 corresponds to (1-b)={omb_at_492:.3f} (expected 0.62-0.68)")

# Interpolate sigma8 at fixed (1-b) for N=492
for omb_target in [0.68, 0.80, 0.834]:
    # Find closest omb in grid
    # Interpolate: for each sigma8, get N_pred at omb_target via interpolation over omb
    N_vs_sigma8 = []
    for sigma8 in sigma8_vals:
        sub_s = df[df['sigma8']==sigma8].sort_values('one_minus_b')
        f = interp1d(sub_s['one_minus_b'].values, sub_s['N_pred'].values, kind='linear', fill_value='extrapolate')
        N_at_omb = float(f(omb_target))
        N_vs_sigma8.append((sigma8, N_at_omb))
    N_vs_sigma8 = np.array(N_vs_sigma8)
    # Now interpolate sigma8 vs N
    f2 = interp1d(N_vs_sigma8[:,1], N_vs_sigma8[:,0], kind='linear', fill_value='extrapolate')
    sigma8_match = float(f2(492))
    S8_match = sigma8_match * np.sqrt(OM0/0.3)
    print(f"  (1-b)={omb_target:.3f}: sigma8={sigma8_match:.4f} S8={S8_match:.4f} matching N=492")

# Marginalization over (1-b) prior 0.834+/-0.113
# Build 2D interpolator for N_pred(omb, sigma8)
omb_unique = np.sort(df['one_minus_b'].unique())
s8_unique = np.sort(df['sigma8'].unique())
N_grid = df.pivot(index='one_minus_b', columns='sigma8', values='N_pred').values
# N_grid shape (n_omb, n_s8) with omb rows, s8 cols
interp2d = RegularGridInterpolator((omb_unique, s8_unique), N_grid, method='linear', bounds_error=False, fill_value=None)

# Fine sigma8 grid for posterior
sigma8_fine = np.linspace(0.70, 0.85, 151)
omb_fine = np.linspace(0.40, 1.2, 300)
prior_mean = 0.834
prior_std = 0.113
prior_pdf = lambda x: np.exp(-0.5*((x-prior_mean)/prior_std)**2) / (prior_std*np.sqrt(2*np.pi))

posterior = []
for s8 in sigma8_fine:
    # Integrate over omb
    pts = np.column_stack([omb_fine, np.full_like(omb_fine, s8)])
    N_vals = interp2d(pts)
    # Poisson likelihood: P(492|N) ~ Poisson, use log
    # For large N, use Gaussian approx or exact Poisson
    # Use Gaussian likelihood for stability: exp(-(N-492)^2/(2*492))
    # Also try Poisson
    from scipy.stats import poisson
    # Poisson PMF, handle N_vals that may be non-integer
    # Use Gaussian approx for now
    like = np.exp(-0.5*(N_vals - 492)**2 / 492)
    # Alternative: poisson.pmf(492, N_vals) - but N_vals can be 0
    prior_vals = prior_pdf(omb_fine)
    integrand = like * prior_vals
    p_s8 = np.trapz(integrand, omb_fine)
    posterior.append(p_s8)

posterior = np.array(posterior)
posterior /= np.trapz(posterior, sigma8_fine)

# Compute stats
cdf = np.cumsum(posterior) * (sigma8_fine[1]-sigma8_fine[0])
# Normalize cdf
cdf /= cdf[-1]
mean_s8 = np.trapz(sigma8_fine * posterior, sigma8_fine)
var_s8 = np.trapz(sigma8_fine**2 * posterior, sigma8_fine) - mean_s8**2
std_s8 = np.sqrt(var_s8)
median_s8 = float(np.interp(0.5, cdf, sigma8_fine))
lo16 = float(np.interp(0.16, cdf, sigma8_fine))
hi84 = float(np.interp(0.84, cdf, sigma8_fine))
print(f"Marginalized sigma8: mean={mean_s8:.4f} std={std_s8:.4f} median={median_s8:.4f} 68%=[{lo16:.4f},{hi84:.4f}]")
S8_factor = np.sqrt(OM0/0.3)
print(f"Marginalized S8: mean={mean_s8*S8_factor:.4f} std={std_s8*S8_factor:.4f} median={median_s8*S8_factor:.4f} 68%=[{lo16*S8_factor:.4f},{hi84*S8_factor:.4f}]")

# Save posterior
post_df = pd.DataFrame({'sigma8': sigma8_fine, 'S8': sigma8_fine*S8_factor, 'posterior': posterior})
post_df.to_csv(OUTDIR / 'posterior_sigma8.csv', index=False)

# Summary JSON
summary = {
    'Y_star_Mpc2': float(Y_star_phys),
    'Y_star_incorrect': 2.42e-5,
    'Y_star_ratio': float(Y_star_phys/2.42e-5),
    'mass_threshold_shift_factor': float((Y_star_phys/2.42e-5)**(1/1.79)),
    'sigma_lnY': 0.127,
    'Omega_sky_deg2': 26814,
    'Omega_m': OM0,
    'h': h,
    'HMF': 'Tinker08 500c',
    'selection': 'q>6 C(Y,theta) MMF3_cosmology',
    'validation_omb_at_sigma8_0p811_N492': float(omb_at_492),
    'sigma8_at_omb_0p68_N492': None,
    'sigma8_at_omb_0p80_N492': None,
    'sigma8_at_omb_0p834_N492': None,
    'marginalized_sigma8_mean': float(mean_s8),
    'marginalized_sigma8_std': float(std_s8),
    'marginalized_sigma8_median': float(median_s8),
    'marginalized_sigma8_16th': float(lo16),
    'marginalized_sigma8_84th': float(hi84),
    'marginalized_S8_mean': float(mean_s8*S8_factor),
    'marginalized_S8_std': float(std_s8*S8_factor),
    'marginalized_S8_median': float(median_s8*S8_factor),
    'marginalized_S8_16th': float(lo16*S8_factor),
    'marginalized_S8_84th': float(hi84*S8_factor),
    'prior_1b_mean': prior_mean,
    'prior_1b_std': prior_std,
    'N_obs': 492,
    'grid_shape': [len(omb_unique), len(s8_unique)],
    'N_M': 100, 'N_z': 60
}
# Fill sigma8 at fixed omb
for omb_target in [0.68, 0.80, 0.834]:
    N_vs_s8 = []
    for sigma8 in sigma8_vals:
        sub_s = df[df['sigma8']==sigma8].sort_values('one_minus_b')
        f = interp1d(sub_s['one_minus_b'].values, sub_s['N_pred'].values, kind='linear', fill_value='extrapolate')
        N_vs_s8.append((sigma8, float(f(omb_target))))
    N_vs_s8 = np.array(N_vs_s8)
    f2 = interp1d(N_vs_s8[:,1], N_vs_s8[:,0], kind='linear', fill_value='extrapolate')
    s8m = float(f2(492))
    key = f'sigma8_at_omb_{str(omb_target).replace(".","p")}_N492'
    summary[key] = s8m
    summary[key.replace('sigma8','S8')] = float(s8m * S8_factor)

with open(OUTDIR / 'summary.json', 'w') as f:
    json.dump(summary, f, indent=2)
print(json.dumps(summary, indent=2))

# Contour plot
fig, ax = plt.subplots(figsize=(8,6))
omb_plot = np.linspace(0.55, 0.95, 80)
s8_plot = np.linspace(0.70, 0.85, 80)
OMB, S8G = np.meshgrid(omb_plot, s8_plot, indexing='ij')
pts = np.column_stack([OMB.ravel(), S8G.ravel()])
N_plot = interp2d(pts).reshape(OMB.shape)
levels = [300, 400, 492, 600, 700, 800]
cs = ax.contour(OMB, S8G, N_plot, levels=levels, colors='k', linewidths=1)
ax.clabel(cs, fmt='%d', fontsize=9)
# Highlight N=492
cs2 = ax.contour(OMB, S8G, N_plot, levels=[492], colors='red', linewidths=2.5)
# Prior band
ax.axvspan(prior_mean-prior_std, prior_mean+prior_std, alpha=0.2, color='blue', label='WL prior 0.834±0.113')
ax.axvline(prior_mean, color='blue', ls='--', lw=1)
# Mark points
for omb_target in [0.68, 0.80, 0.834]:
    N_vs_s8 = []
    for sigma8 in sigma8_vals:
        sub_s = df[df['sigma8']==sigma8].sort_values('one_minus_b')
        f = interp1d(sub_s['one_minus_b'].values, sub_s['N_pred'].values, kind='linear', fill_value='extrapolate')
        N_vs_s8.append((sigma8, float(f(omb_target))))
    N_vs_s8 = np.array(N_vs_s8)
    f2 = interp1d(N_vs_s8[:,1], N_vs_s8[:,0], kind='linear', fill_value='extrapolate')
    s8m = float(f2(492))
    ax.plot(omb_target, s8m, 'ro', ms=8)
    ax.annotate(f'({omb_target:.3f},{s8m:.3f})', (omb_target, s8m), textcoords='offset points', xytext=(5,5), fontsize=8)
ax.set_xlabel('(1-b)')
ax.set_ylabel('sigma8')
ax.set_title('N_pred(1-b, sigma8) completeness-convolved, Omega_m=0.315, 26814 deg2')
ax.legend(fontsize=9)
ax.set_xlim(0.55, 0.95)
ax.set_ylim(0.70, 0.85)
plt.tight_layout()
plt.savefig(OUTDIR / 'npred_contour.png', dpi=150)
print("Contour saved")

# Slice plot
fig2, ax2 = plt.subplots(figsize=(8,5))
for omb_target, color in zip([0.68, 0.80, 0.834], ['red','blue','green']):
    N_vs_s8 = []
    for sigma8 in sigma8_vals:
        sub_s = df[df['sigma8']==sigma8].sort_values('one_minus_b')
        f = interp1d(sub_s['one_minus_b'].values, sub_s['N_pred'].values, kind='linear', fill_value='extrapolate')
        N_vs_s8.append((sigma8, float(f(omb_target))))
    N_vs_s8 = np.array(N_vs_s8)
    ax2.plot(N_vs_s8[:,0], N_vs_s8[:,1], 'o-', color=color, label=f'(1-b)={omb_target:.3f}')
ax2.axhline(492, color='k', ls='--', label='N=492')
ax2.set_xlabel('sigma8')
ax2.set_ylabel('N_pred')
ax2.set_title('N_pred vs sigma8 at fixed (1-b)')
ax2.legend()
plt.tight_layout()
plt.savefig(OUTDIR / 'npred_slices.png', dpi=150)
print("Slices saved")

# Y* and completeness note
with open(OUTDIR / 'ystar_and_completeness_note.md', 'w') as f:
    f.write("# Y* and Completeness Note\n\n")
    f.write(f"## Y* Normalization\n")
    f.write(f"Planck 2015 XXIV Eq.7: D_A^2 Y500 /1e-4 = Y* E(z)^(2/3) (M/6e14)^1.79 (h/0.7)^-0.21, Y*=10^-0.19=0.6457\n")
    f.write(f"Physical Y* = 1e-4 * 0.6457 = 6.46e-5 Mpc^2\n")
    f.write(f"Incorrect 2.42e-5 is factor 2.67 low. Mass threshold M ~ Y^(1/1.79), so M threshold shifts by 2.67^(1/1.79)=1.71x\n")
    f.write(f"At z=0.4, D_A~1100 Mpc, E~1.2, threshold Y~1e-3 arcmin2 corresponds to M~5e14 vs 8.5e14 Msun\n")
    f.write(f"At z=0.6, shift similar ~1.7x, explaining 1.5-2e15 Msun thresholds in incorrect model.\n\n")
    f.write(f"## Completeness vs Hard Cut\n")
    f.write(f"C>=0.8 hard threshold ignores 20% incompleteness above threshold and Eddington scatter.\n")
    f.write(f"Scatter sigma_lnY=0.127 boosts counts by ~10-15% due to steep HMF (more low-mass up-scattered than high-mass down-scattered).\n")
    f.write(f"Completeness-convolved N_pred = Omega_sky * int dz dM dn/dM * C_eff(Y(M,z),theta(M,z)) * dV/dz/dOmega\n")
    f.write(f"Hard cut N(>M_thresh) overestimates at low z and underestimates at high z vs full convolution.\n")

print("DONE")
