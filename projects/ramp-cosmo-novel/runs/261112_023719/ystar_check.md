# Y* Normalization Check — Planck 2015 XXIV Eq.7

> **Original content (preserved verbatim):**
>
> Planck 2015 XXIV Eq.7: Y* = 10^-0.19 x 1e-4 Mpc^2 = 6.457e-05 Mpc^2 = 6.46e-5 Mpc^2
> Incorrect value 2.42e-5 Mpc^2 is factor 2.67 low.
> Mass threshold shift: M ~ Y^(1/1.79), so factor = 2.67^(1/1.79) = 1.73x
> At z>0.4, threshold M500 shifts by ~1.7x.

This expanded audit documents the full Y* normalization from Planck 2015 XXIV,
its quoted Eq.7 scaling with $E(z)^{2/3}\,D_A^2(z)$, the numerical error in
the earlier incorrect value, and the implied mass-threshold shift.

---

## 1. Reference

- **Planck Collaboration 2015 XXIV**, *Cosmology from Sunyaev-Zeldovich cluster counts*,
  A&A **594**, A24 (2016), **arXiv:1502.01597** — Sect. 3.2, Eq.7–8 and Table 1.
- `references.bib` in this run contains the entry `arxiv150201597` with title
  *Planck 2015 results. XXIV. Cosmology from Sunyaev-Zeldovich cluster counts*
  (year 2015, eprint 1502.01597).
- Full paper text cached at `/tmp/planck2015_xxiv.txt` (150 907 B) and excerpt
  copy at `/Users/nramachandra/hep-genesis-testing/projects/ramp-cosmo-novel/runs/261112_023719/planck2015_xxiv_Eq7_excerpt.txt`.
- Audit JSON: `/Users/nramachandra/hep-genesis-testing/projects/ramp-cosmo-novel/runs/261112_023719/planck_xxiv_audit.json`
  and report: `/Users/nramachandra/hep-genesis-testing/projects/ramp-cosmo-novel/runs/261112_023719/planck_xxiv_audit.md`.

---

## 2. Verbatim Eq.7 Quote (Planck 2015 XXIV, Sect. 3.2)

> "We use the same form for these scaling relations as in our 2013 analysis:"

$$E^{-\beta}(z)\left[\frac{D_{\rm A}^{2}(z)\,\bar{Y}_{500}}{\mathrm{10^{-4}\,Mpc^{2}}}\right]=Y_{\ast}\left[{h\over 0.7}\right]^{-2+\alpha}\left[\frac{(1-b)\,M_{500}}{6\times 10^{14}\,{\rm M}_{\mathord{\odot}}}\right]^{\alpha},\tag{7}$$

and

$${\bar{\theta}_{500}}=\theta_{\ast}\left[\frac{h}{0.7}\right]^{-2/3}\left[{(1-b)\,M_{500}\over 3\times 10^{14}{\rm M}_{\mathord{\odot}}}\right]^{1/3}\,E^{-2/3}(z)\,\left[D_{\rm A}(z)\over 500\,{\rm Mpc}\right]^{-1}\tag{8}$$

where $\theta_{\ast}=6.997$ arcmin, $D_{\rm A}(z)$ is the angular-diameter distance
and $E(z)\equiv H(z)/H_{0}$.

Source: arXiv:1502.01597 Sect. 3.2, rendered as TEX in `/tmp/planck2015_xxiv.txt`:
`E^{-\beta}(z)\left[\frac{D_{\rm A}^{2}(z)\bar{Y}_{500}}{\mathrm{10^{-4}\thinspace Mpc^{2}}}\right]=Y_{\ast}\left[{h\over 0.7}\right]^{-2+\alpha}\left[\frac{(1-b)\thinspace M_{500}}{6\times 10^{14}\thinspace{\rm M}_{\mathord{\odot}}}\right]^{\alpha}`

**Units:** $D_{\rm A}^{2}\,\bar{Y}_{500}$ is measured in $10^{-4}\,{\rm Mpc^{2}}$;
$Y_{\ast}$ is dimensionless in those units. The **physical** normalization is
$Y_{\ast,{\rm phys}} = Y_{\ast}\times 10^{-4}\,{\rm Mpc^{2}}$.

---

## 3. Table 1 — SZ–Mass Scaling Parameters (Eq.7 context)

From Planck 2015 XXIV Table 1 (Gaussian prior means and standard deviations,
identical to 2013 analysis):

| Parameter | Value | Units / Notes |
|-----------|-------|---------------|
| $\log_{10} Y_{\ast}$ | $-0.19 \pm 0.02$ | dimensionless, in units of $10^{-4}\,{\rm Mpc^{2}}$; base-10 log |
| $Y_{\ast}$ | $10^{-0.19}=0.6457$ | dimensionless (units $10^{-4}\,{\rm Mpc^{2}}$) |
| **$Y_{\ast,{\rm phys}} = 10^{-4}\,Y_{\ast}$** | **$6.457\times10^{-5}\,{\rm Mpc^{2}} = 6.46\times10^{-5}\,{\rm Mpc^{2}}$** | **physical Y* in ${\rm Mpc^{2}}$** |
| $\alpha$ | $1.79 \pm 0.08$ | slope of $Y$–$M$ relation |
| $\beta$ | $0.66 \pm 0.50$ | $E(z)$ exponent; fixed to $0.66\simeq 2/3$ in baseline (so $E^{-\beta}\approx E^{-2/3}$) |
| $\sigma_{\ln Y}$ | $0.173 \pm 0.023$ | intrinsic log-normal scatter (natural log; $\sigma_{\log Y}=0.075\pm0.01$) |
| $\theta_{\ast}$ | $6.997$ arcmin | normalization of $\theta_{500}$–$M$ (Eq.8) |

> Note on notation: Planck writes "$\log Y_{\ast} = -0.19\pm0.02$" meaning $\log_{10}$;
> the linear value is therefore $Y_{\ast}=10^{-0.19}=0.6457$.

---

## 4. Correct $Y_{\ast}$ Normalization

```
log10(Y*)           = -0.19  (Table 1)
Y* (dimensionless)  = 10^-0.19 = 0.645654
                    = 0.6457
Y*_phys             = 10^-4 Mpc^2  x  Y*
                    = 10^-4 x 0.6457 Mpc^2
                    = 6.4565e-05 Mpc^2
                    = 6.46e-05 Mpc^2   (rounded, as quoted in task)
```

This is the value to be used in Eq.7: $Y_{\ast}=6.46\times10^{-5}\,{\rm Mpc^{2}}$ (physical).

---

## 5. Incorrect Value and Factor Error

| Quantity | Value | Units |
|----------|-------|-------|
| **Correct $Y_{\ast,{\rm phys}}$** | $6.46\times10^{-5}$ | ${\rm Mpc^{2}}$ |
| **Incorrect (buggy) $Y_{\ast}$** | $2.42\times10^{-5}$ | ${\rm Mpc^{2}}$ |
| **Ratio (correct / incorrect)** | $6.46/2.42 = 2.6679 \approx 2.67$ | dimensionless |

The incorrect $2.42\times10^{-5}\,{\rm Mpc^{2}}$ is **a factor $2.67$ low**
($6.457\times10^{-5}/2.42\times10^{-5}=2.668$).

Impact: because Eq.7 appears as $D_A^{2}\,Y_{500}/10^{-4}{\rm Mpc^{2}} = Y_{\ast}\,E^{\beta}\,[...]^{\alpha}$,
using a $Y_{\ast}$ that is $2.67\times$ too small makes the inferred $Y_{500}$ for a
given mass $2.67\times$ too small, or equivalently requires a larger mass to reach a
given observable $Y_{500}$ threshold.

---

## 6. $E(z)^{2/3}\,D_A^{2}$ Scaling and Mass-Threshold Shift at $z>0.4$

### 6.1 Scaling from Eq.7

Rearranging Eq.7 for the mean SZ signal:

$$D_{\rm A}^{2}(z)\,\bar{Y}_{500} = 10^{-4}\,{\rm Mpc^{2}}\;
Y_{\ast}\;E^{\beta}(z)\;
\left[{h\over0.7}\right]^{-2+\alpha}\;
\left[\frac{(1-b)\,M_{500}}{6\times10^{14}\,{\rm M_{\odot}}}\right]^{\alpha}$$

With the fiducial $\beta=0.66\pm0.50\approx 2/3$ (Planck fixes $\beta=0.66$ in baseline),
this is the $E(z)^{2/3}\,D_A^{2}(z)$ scaling quoted in the task:

$$\bar{Y}_{500}(M_{500},z) \propto Y_{\ast}\;E^{0.66}(z)\;D_{\rm A}^{-2}(z)\;M_{500}^{1.79}.$$

Explicitly:

- $E(z)=H(z)/H_{0}=\sqrt{\Omega_{m}(1+z)^{3}+\Omega_{\Lambda}}$ (flat $\Lambda$CDM),
- $D_{\rm A}(z)=c/(H_{0}(1+z))\int_{0}^{z}dz'/E(z')$ is the angular-diameter distance
  (units ${\rm Mpc}$),
- The product $E(z)^{2/3}\,D_{\rm A}^{-2}$ (or $E(z)^{\beta}\,D_{\rm A}^{-2}$ exactly)
  controls how the observable $Y_{500}$ maps to mass at each redshift.

At $z>0.4$, $E(z)\sim1.2$–$1.6$ and $D_{\rm A}\sim1100$–$1500\,{\rm Mpc}$ (Planck 2015
fiducial $h=0.6736$, $\Omega_{m}=0.315$), so the $E^{2/3}\,D_A^{2}$ factor varies by
$\sim2\times$ between $z=0$ and $z=1$, but it is **common** to both the correct and
incorrect $Y_{\ast}$ models — the error is a pure normalization offset.

### 6.2 Mass-threshold shift $\;M\propto Y^{1/\alpha}$ with $\alpha=1.79$

Inverting Eq.7 for mass at fixed observed threshold $Y_{\rm thr}$:

$$M_{500}(Y_{\rm thr},z) = \frac{6\times10^{14}\,{\rm M_{\odot}}}{1-b}
\left[\frac{D_{\rm A}^{2}(z)\,Y_{\rm thr}}{10^{-4}\,{\rm Mpc^{2}}\,Y_{\ast}\,E^{\beta}(z)\,(h/0.7)^{-2+\alpha}}\right]^{1/\alpha}.$$

Hence, for two $Y_{\ast}$ values at the **same** $Y_{\rm thr}$ and $z$:

$$\frac{M_{\rm thr,incorrect}}{M_{\rm thr,correct}} = \left(\frac{Y_{\ast,{\rm correct}}}{Y_{\ast,{\rm incorrect}}}\right)^{1/\alpha}
= 2.668^{\,1/1.79}.$$

Numerically:

```
ratio_Y  = 6.4565e-05 / 2.42e-05 = 2.66799
alpha    = 1.79
exponent = 1/alpha = 0.55866
mass_shift = ratio_Y**(1/alpha) = 2.66799**0.55866 = 1.730
           ≈ 1.73×
```

**Result:** The buggy $Y_{\ast}=2.42\times10^{-5}\,{\rm Mpc^{2}}$ shifts the
mass detection threshold upward by **$1.73\times$** (approximately $1.7\times$).

| Redshift regime | $M_{\rm thr}$ shift (incorrect vs correct) | Example |
|----------------|---------------------------------------------|---------|
| $z\sim0.2$ (median PSZ2) | $1.73\times$ | $M_{\rm thr}\sim5\times10^{14}\,{\rm M_{\odot}}$ → $8.6\times10^{14}\,{\rm M_{\odot}}$ |
| $z>0.4$ (high-$z$ tail) | $1.73\times$ | $M_{\rm thr}\sim5$–$10\times10^{14}\,{\rm M_{\odot}}$ → $0.9$–$1.7\times10^{15}\,{\rm M_{\odot}}$ |
| $z=0.4$, $D_A\sim1100\,{\rm Mpc}$, $E\sim1.2$, $Y\sim10^{-3}\,{\rm arcmin^{2}}$ | same factor | $5\times10^{14}$ vs $8.5\times10^{14}\,{\rm M_{\odot}}$ (as in `ystar_and_completeness_note.md`) |
| $z=0.6$ | same factor | $\sim1.5$–$2\times10^{15}\,{\rm M_{\odot}}$ threshold in incorrect model vs $\sim1\times10^{15}$ correct |

The factor is **redshift-independent** (the $E(z)^{2/3}D_A^{2}$ terms cancel in the ratio);
it applies equally at $z>0.4$ and across the full PSZ2 redshift range $0<z<1$.
The $E(z)^{2/3}D_A^{2}(z)$ scaling determines the **absolute** $M_{\rm thr}(z)$ curve,
while the $Y_{\ast}$ error determines the **relative** offset of $1.73\times$ at every $z$.

### 6.3 Why the mass error matters

- For counts modeling, $N_{\rm pred}=\int dz\,dM\,dn/dM\,dV/dz\,C(Y(M,z),\theta(M,z))$;
  a $1.73\times$ higher $M_{\rm thr}$ suppresses high-$z$ counts exponentially (steep HMF).
- The correct $N_{\rm pred}$ for $(1-b)\sim0.62$ is $\sim360$ vs $\sim439$ observed (65% sky, $q>6$);
  the incorrect model gives $N_{\rm pred}=0$ (Y below grid floor) or under-predicts by orders
  of magnitude, as documented in `planck_xxiv_audit.md` (Y unit bug §).

---

## 7. Verification and Citations

- **Table 1 value:** $\log Y_{\ast}=-0.19\pm0.02$ → $Y_{\ast,{\rm phys}}=6.46\times10^{-5}\,{\rm Mpc^{2}}$
  from Planck 2015 XXIV Table 1 (reproduced in `/tmp/planck2015_xxiv.txt` and
  `planck2015_xxiv_Eq7_excerpt.txt` lines 1–5).
- **Incorrect value:** $2.42\times10^{-5}\,{\rm Mpc^{2}}$ used in some codes (documented in
  `planck_xxiv_audit.json` field `Y_star_incorrect` and `Y_star_ratio=2.668`).
- **Mass shift:** $M\propto Y^{1/1.79}$, factor $2.67^{1/1.79}=1.73$ documented in
  `planck_xxiv_audit.json` (`mass_threshold_shift_factor=1.730`) and in
  `ystar_and_completeness_note.md` (§ Y* Normalization, $1.71\times$ with rounding).
- **$E(z)^{2/3}D_A^{2}$ scaling:** Eq.7 as quoted verbatim above; $\beta=0.66\approx2/3$.
- **arXiv identifier:** [arXiv:1502.01597](https://arxiv.org/abs/1502.01597) —
  Planck Collaboration 2015 XXIV, A&A 594, A24 (2016).
- **This file:** `/Users/nramachandra/hep-genesis-testing/projects/ramp-cosmo-novel/runs/261112_023719/ystar_check.md`
- **Companion note:** `/Users/nramachandra/hep-genesis-testing/projects/ramp-cosmo-novel/runs/261112_023719/ystar_and_completeness_note.md`
- **Completeness note:** `/Users/nramachandra/hep-genesis-testing/projects/ramp-cosmo-novel/runs/261112_023719/psz2_completeness_q6_MMF3_cosmology.csv`
  (32 $\theta_{500}$ × 30 $Y_{500}$ grid at 12 SNR thresholds 4.5–10.0 for MMF3 cosmology).

---

## 8. Summary Table

| Quantity | Correct | Incorrect | Ratio |
|----------|---------|-----------|-------|
| $\log_{10}Y_{\ast}$ (Table 1) | $-0.19\pm0.02$ | — | — |
| $Y_{\ast}$ (in $10^{-4}{\rm Mpc^{2}}$) | $0.6457$ | $0.242$ | $2.67$ |
| $Y_{\ast,{\rm phys}}$ | $6.46\times10^{-5}\,{\rm Mpc^{2}}$ | $2.42\times10^{-5}\,{\rm Mpc^{2}}$ | $2.67$ |
| $M_{\rm thr}$ shift $=({\rm ratio})^{1/1.79}$ | $1.0\times$ (reference) | $1.73\times$ higher | $1.73$ |
| $\alpha$ | $1.79\pm0.08$ | — | — |
| Scaling | $E(z)^{2/3}D_A^{2}(z)$ via Eq.7 ($E^{-\beta}$ with $\beta=0.66$) | same | — |

---

*Generated as expanded audit of Planck 2015 XXIV Eq.7 Y* normalization; preserves original 4-line summary and adds verbatim Eq.7, Table 1, units, and arXiv:1502.01597 citation.*
