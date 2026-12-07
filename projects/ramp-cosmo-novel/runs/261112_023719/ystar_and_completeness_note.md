# Y* and Completeness Note

## Y* Normalization
Planck 2015 XXIV Eq.7: D_A^2 Y500 /1e-4 = Y* E(z)^(2/3) (M/6e14)^1.79 (h/0.7)^-0.21, Y*=10^-0.19=0.6457
Physical Y* = 1e-4 * 0.6457 = 6.46e-5 Mpc^2
Incorrect 2.42e-5 is factor 2.67 low. Mass threshold M ~ Y^(1/1.79), so M threshold shifts by 2.67^(1/1.79)=1.71x
At z=0.4, D_A~1100 Mpc, E~1.2, threshold Y~1e-3 arcmin2 corresponds to M~5e14 vs 8.5e14 Msun
At z=0.6, shift similar ~1.7x, explaining 1.5-2e15 Msun thresholds in incorrect model.

## Completeness vs Hard Cut
C>=0.8 hard threshold ignores 20% incompleteness above threshold and Eddington scatter.
Scatter sigma_lnY=0.127 boosts counts by ~10-15% due to steep HMF (more low-mass up-scattered than high-mass down-scattered).
Completeness-convolved N_pred = Omega_sky * int dz dM dn/dM * C_eff(Y(M,z),theta(M,z)) * dV/dz/dOmega
Hard cut N(>M_thresh) overestimates at low z and underestimates at high z vs full convolution.
