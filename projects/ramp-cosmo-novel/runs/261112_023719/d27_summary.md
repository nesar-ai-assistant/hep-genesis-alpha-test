# D-27 Joint redshift-mass fit — summary

Matched catalogue: `/Users/nramachandra/hep-genesis-testing/projects/ramp-cosmo-novel/runs/261112_023719/xmatch_planck_psz2__act_dr6.csv`  

Used pairs: **386** (raw 386)  

Pivots: z_pivot=0.300 (primary), z_pivot_secondary=0.500, z_break=0.300, z_target=0.210, M_pivot=3.000 x1e14 Msun (median M500_a)  

MC draws: 10000 per model, seeds 0..  

Pivot sensitivity |Δ(1-b)| single=0.0001 (zp03=0.831 vs zp05=0.831), joint=0.0008 (zp03=0.875 vs zp05=0.874)  


## OLS fits (ln R = ln M_ACT/M_PSZ2) — primary pivot

| Model | params | a (lnR at pivot/break) | slope(s) | sigma | R2 | AIC | BIC | delta BIC |
|-------|--------|--------------------------|----------|-------|----|-----|-----|-----------|
| single-beta | a, b | 0.156±0.019 | b=-0.404±0.161 | 0.368 | 0.0161 | -768.0 | -756.2 | 6.5 |
| joint (z,M) | a, beta_z, beta_M | 0.088±0.042 | beta_z=-0.644±0.209, beta_M=0.120±0.067 | 0.367 | 0.0243 | -769.3 | -753.4 | 9.2 |
| broken power-law | a, b_low, b_high | 0.065±0.032 | b_low=-1.337±0.307, b_high=0.562±0.315 | 0.362 | 0.0474 | -778.5 | -762.7 | 0.0 |

Mapping to hydrostatic bias: (1-b) = 1/R = exp(-lnR), so (1-b)_pivot = exp(-a), beta_{1-b} = -b (or -beta_z/beta_M etc.).

- **single-beta** : (1-b)_pivot = 0.856±0.016, beta_{1-b} = {'b': 0.40356081227999563}  
- **joint (z,M)** : (1-b)_pivot = 0.916±0.039, beta_{1-b} = {'beta_z': 0.6442018531826087, 'beta_M': -0.12044707242471157}  
- **broken power-law** : (1-b)_pivot = 0.937±0.030, beta_{1-b} = {'b_low': 1.3366546503639816, 'b_high': -0.5618828403495951}  

## OLS fits — secondary pivot z_pivot=0.5

- **single-beta zp05** : a=0.098±0.033, slopes={'b': 0.4035608122799961}, (1-b)_pivot=0.906±0.030  
- **joint (z,M) zp05** : a=-0.005±0.066, slopes={'beta_z': 0.6442018531826108, 'beta_M': -0.12044707242471192}, (1-b)_pivot=1.005±0.066  
- **broken power-law zp05** : a=0.065±0.032, slopes={'b_low': 1.3366546503639816, 'b_high': -0.5618828403495951}, (1-b)_pivot=0.937±0.030  

## Extrapolation to z=0.21 (MC propagation) — primary

| Model | (1-b)_hat | median | p16 | p84 | mean±std | R_hat |
|-------|-----------|--------|-----|-----|----------|-------|
| single-beta | 0.831 | 0.831 | 0.815 | 0.848 | 0.831±0.017 | 1.203 |
| joint (z,M) M=M_pivot | 0.875 | 0.875 | 0.846 | 0.905 | 0.876±0.030 | 1.143 |
| joint (z,M) M=0.5dex low | 1.005 | 1.006 | 0.905 | 1.120 | 1.012±0.110 | 0.995 |
| joint (z,M) M=0.5dex high | 0.761 | 0.762 | 0.724 | 0.802 | 0.763±0.039 | 1.313 |
| broken power-law | 0.852 | 0.852 | 0.834 | 0.870 | 0.852±0.018 | 1.174 |

## Extrapolation to z=0.21 — secondary pivot (z_pivot=0.5)

- **single_beta zp05** : (1-b) median=0.831 [0.815, 0.848] R_med=1.203  
- **joint zp05** : (1-b) median=0.874 [0.844, 0.905] R_med=1.144  
- **joint_M_lo zp05** : (1-b) median=1.007 [0.906, 1.120] R_med=0.993  
- **joint_M_hi zp05** : (1-b) median=0.762 [0.723, 0.802] R_med=1.312  
- **broken zp05** : (1-b) median=0.852 [0.834, 0.869] R_med=1.174  

Notes:  

- Joint extrapolation is at M=M_pivot (lnM=0) to give mass-marginalised (1-b). Rows with ±0.5 dex show mass sensitivity.  

- Broken extrapolation uses low-z branch (z_target < z_break).  

- MC draws are multivariate Normal from OLS covariance; (1-b)=exp(-lnR_pred).  

- Pivot sensitivity: single Δ= 0.0001, joint Δ= 0.0008, broken Δ= 0.0002 — near-zero indicates invariant extrapolation.  


## Comparison to D-24

D-24: beta=-0.361±0.151, (1-b)_full=0.831±0.017, (1-b)_cut=0.753±0.022  

d-24 beta=-0.361±0.151 full, -0.307±0.216 cut; (1-b)=0.831±0.017 full, 0.753±0.022 cut at z=0.21  


## Model comparison

Best BIC: **broken power-law** (lowest BIC). Delta BIC <2 is negligible, 2-6 positive, 6-10 strong, >10 very strong (Kass & Raftery).  


## Data summary

z median 0.251 mean 0.277 [0.030, 0.972]  

M500_a median 5.164  M500_b median 6.254  R median 1.253 mean 1.260  

lnR mean 0.166 std 0.370  


## Method

single-beta: lnR = a + b*ln((1+z)/(1+z_pivot)). joint: lnR = a + beta_z*ln1pz + beta_M*ln(M/M_pivot). broken: lnR = a + b_low*x_low + b_high*x_high, x=ln((1+z)/(1+z_break)), continuous at break. a is lnR at pivot/break. (1-b)=exp(-a) at pivot. Extrapolation to z=0.21 sets lnM=0 for joint (M=M_pivot) and uses low branch for broken. Dual zpivot: fits repeated for z_pivot=0.3 and 0.5; pivot sensitivity is |Δ(1-b)| at z_target.  

OLS: y = X beta, cov = sigma2 (X^T X)^-1, sigma2=RSS/(n-p). BIC=n ln(RSS/n)+k ln n, k=p+1.  


## Files

- `d27_zmass_fit.json` — full fit parameters, covariance, extrapolations (dual zpivot)  

- `d27_bic_comparison.csv` — BIC/AIC/R2 per model (primary)  

- `d27_bic_comparison_zp05.csv` — BIC/AIC/R2 per model (secondary)  

- `d27_extrapolation_comparison.csv` — MC (1-b) at z=0.21 (primary)  

- `d27_extrapolation_comparison_zp05.csv` — MC (1-b) at z=0.21 (secondary)  

- `d27_joint_fit.png` — diagnostic figure (R vs z, R vs M, residuals, log-space)  

- `d27_summary.md` — this file  
