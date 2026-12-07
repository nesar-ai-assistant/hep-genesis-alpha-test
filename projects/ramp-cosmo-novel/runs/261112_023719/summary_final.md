# Final Consolidated S8 Table: Planck vs KiDS-Legacy vs PSZ2 Counts

## Method
- PSZ2 COSMO 492-object sample, Tinker08 500c HMF, q>6 C(Y,theta) MMF3_cosmology completeness (32x30 bins), sigma_lnY=0.127, 26814 deg2, Omega_m=0.315 fixed, h=0.6736
- N_pred grid 14x10 (1-b 0.55-0.95 x sigma8 0.70-0.85) via converge_npred.py compute_Npred, interpolated with RegularGridInterpolator (verified <1% error)
- Y* = 6.46e-5 Mpc2 (1e-4 x 10^-0.19, Planck 2015 XXIV Eq.7), not 2.42e-5 Mpc2
- Posterior p(sigma8) = integral Gaussian(1-b) * exp(-(N_pred-492)^2/(2*492)) d(1-b), S8=sigma8*sqrt(0.315/0.3)
- Priors: chain (1-b)=0.834+/-0.113, chain_z021 0.88+/-0.13, direct Duffy08 1.147+/-0.074, direct Diemer19 1.234+/-0.074, each extrapolated to z=0.21 via (1+z)/(1+zpivot)^beta with beta=-0.31+/-0.23 Monte Carlo 10k
- Planck 2018 TT,TE,EE+lowE+lensing chain (25225 samples): S8=0.8315+/-0.0128; KiDS-Legacy published S8=0.815+0.016/-0.021 (comparison only)
- Tensions: Gaussian |dS8|/sqrt(s1^2+s2^2), KiDS asymmetric facing-side error

## S8 Table (mean/median/68%)
                                            probe                          prior_variant  sigma8_mean  sigma8_median  sigma8_std  sigma8_lo  sigma8_hi  S8_mean  S8_median   S8_std    S8_lo    S8_hi  Omega_m  Omega_m_std      type  prior_mu  prior_sigma
                Planck 2018 TT,TE,EE+lowE+lensing        published chain (25225 samples)     0.811100       0.811100    0.006000   0.805100   0.817100 0.831500   0.831500 0.012800 0.818700 0.844300   0.3153       0.0073 published       NaN          NaN
                         KiDS-Legacy cosmic shear published (2503.19441) comparison only          NaN            NaN         NaN        NaN        NaN 0.815000   0.815000 0.018500 0.794000 0.831000      NaN          NaN published       NaN          NaN
PSZ2 counts (492, Tinker08 500c, q>6, 26814 deg2)                                  chain     0.752066       0.746804    0.042111   0.710748   0.791630 0.770638   0.765246 0.043151 0.728300 0.811179   0.3150       0.0000 this work  0.834000     0.113000
PSZ2 counts (492, Tinker08 500c, q>6, 26814 deg2)                             chain_z021     0.737961       0.731489    0.045126   0.695508   0.779947 0.756185   0.749553 0.046240 0.712683 0.799207   0.3150       0.0000 this work  0.880000     0.130000
PSZ2 counts (492, Tinker08 500c, q>6, 26814 deg2)                         direct_Duffy08     0.661383       0.660019    0.017119   0.643807   0.677703 0.677716   0.676318 0.017542 0.659705 0.694439   0.3150       0.0000 this work  1.147000     0.074000
PSZ2 counts (492, Tinker08 500c, q>6, 26814 deg2)                        direct_Diemer19     0.642611       0.641325    0.015440   0.626627   0.657275 0.658480   0.657162 0.015821 0.642101 0.673507   0.3150       0.0000 this work  1.234000     0.074000
PSZ2 counts (492, Tinker08 500c, q>6, 26814 deg2)                    direct_Duffy08_z021     0.650294       0.648655    0.019133   0.630657   0.668585 0.666353   0.664674 0.019606 0.646231 0.685096   0.3150       0.0000 this work  1.199687     0.088419
PSZ2 counts (492, Tinker08 500c, q>6, 26814 deg2)                   direct_Diemer19_z021     0.632170       0.630198    0.016575   0.614508   0.648079 0.647782   0.645761 0.016985 0.629683 0.664084   0.3150       0.0000 this work  1.293813     0.089438

## Tensions (sigma)
       prior_variant  PSZ2_S8_mean  PSZ2_S8_std  Planck_KiDS_sigma  Planck_PSZ2_sigma  KiDS_PSZ2_sigma  Planck_KiDS_dS8  Planck_PSZ2_dS8  KiDS_PSZ2_dS8                                                                                                            method
               chain      0.770638     0.043151           0.805271           1.352210         0.924409           0.0165         0.060862       0.044362 Gaussian |dS8|/sqrt(s1^2+s2^2), KiDS asymmetric facing-side error (upper +0.016 toward Planck, lower -0.021 away)
          chain_z021      0.756185     0.046240           0.805271           1.569754         1.158117           0.0165         0.075315       0.058815 Gaussian |dS8|/sqrt(s1^2+s2^2), KiDS asymmetric facing-side error (upper +0.016 toward Planck, lower -0.021 away)
      direct_Duffy08      0.677716     0.017542           0.805271           7.081811         5.017196           0.0165         0.153784       0.137284 Gaussian |dS8|/sqrt(s1^2+s2^2), KiDS asymmetric facing-side error (upper +0.016 toward Planck, lower -0.021 away)
     direct_Diemer19      0.658480     0.015821           0.805271           8.502002         5.952993           0.0165         0.173020       0.156520 Gaussian |dS8|/sqrt(s1^2+s2^2), KiDS asymmetric facing-side error (upper +0.016 toward Planck, lower -0.021 away)
 direct_Duffy08_z021      0.666353     0.019606           0.805271           7.053237         5.173990           0.0165         0.165147       0.148647 Gaussian |dS8|/sqrt(s1^2+s2^2), KiDS asymmetric facing-side error (upper +0.016 toward Planck, lower -0.021 away)
direct_Diemer19_z021      0.647782     0.016985           0.805271           8.638326         6.191229           0.0165         0.183718       0.167218 Gaussian |dS8|/sqrt(s1^2+s2^2), KiDS asymmetric facing-side error (upper +0.016 toward Planck, lower -0.021 away)

## Figures
- s8_final_whisker.png: whisker plot of S8 for Planck, KiDS, PSZ2 variants
- s8_final_om_contour.png: Omega_m-S8 plane with Planck ellipse and PSZ2 bands

## Verdict
VERDICT: A single independently WL-calibrated cluster mass scale does not fully reconcile all three probes; the most discrepant pair is Planck_PSZ2_sigma for direct_Diemer19_z021 at 8.6 sigma.
