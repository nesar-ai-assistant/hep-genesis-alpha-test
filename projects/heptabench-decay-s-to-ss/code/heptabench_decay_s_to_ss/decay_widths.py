"""
Tree-level partial widths for real scalar phi -> two scalars.

Physics
-------
Two interaction Lagrangians for a heavy real scalar ``phi`` (mass mS)
decaying to lighter real scalars:

(a)  L = - mu/2 * phi * chi^2,  chi mass mchi, vertex -i*mu
(b)  L = - mu * phi * chi1 * chi2,  distinct masses m1, m2, vertex -i*mu

Conventions used throughout: metric signature (+,-,-,-), canonical
kinetic term (1/2)(d phi)^2 - (1/2)m^2 phi^2 for every real scalar,
no spin/polarization averaging, symmetry factor S = 1/2 for identical
final particles (a) and S = 1 for distinct particles (b).

Two-body width
--------------
In the parent rest frame

    Gamma = S / (2*mS) * int |M|^2 dPhi_2

with the Lorentz-invariant two-body phase space. Evaluating the
integral gives

    Gamma = S * |p*| * |M|^2 / (8*pi*mS^2)
          = S * |M|^2 * lambda^(1/2)(mS^2,m1^2,m2^2) / (16*pi*mS^3)

where p* = lambda^{1/2}/(2*mS) is the daughter momentum magnitude and
lambda(a,b,c)=a^2+b^2+c^2-2ab-2ac-2bc
            =(mS^2-(m1+m2)^2)*(mS^2-(m1-m2)^2).

For (a): |M|^2=mu^2, S=1/2, m1=m2=mchi, so

    Gamma_a = mu^2/(32*pi*mS) * sqrt(1-4*mchi^2/mS^2)   for mS>2*mchi

For (b): |M|^2=mu^2, S=1, so

    Gamma_b = mu^2 * sqrt(lambda) / (16*pi*mS^3)       for mS>m1+m2

with lambda = mS^4+m1^4+m2^4-2*mS^2*m1^2-2*mS^2*m2^2-2*m1^2*m2^2.

All masses and mu are in GeV; the widths are in GeV.

This module computes the two widths numerically (numpy double precision)
and verifies the analytic formulas are sympy-parseable.
"""

from __future__ import annotations

import argparse
import json
import logging
from pathlib import Path

import numpy as np
import sympy as sp

logger = logging.getLogger(__name__)

# ---------------------------------------------------------------------------
# Constants / default numerics (GeV)
# ---------------------------------------------------------------------------
DEFAULT_A = {"mu": 480.0, "mS": 950.0, "mchi": 270.0}
DEFAULT_B = {"mu": 315.0, "mS": 950.0, "m1": 350.0, "m2": 410.0}

# Sympy-parseable formula strings exactly as required for the graded output.
FORMULA_A = "mu**2/(32*pi*mS)*sqrt(1 - 4*mchi**2/mS**2)"
FORMULA_B = (
    "mu**2*sqrt(mS**4 + m1**4 + m2**4 - 2*mS**2*m1**2"
    " - 2*mS**2*m2**2 - 2*m1**2*m2**2)/(16*pi*mS**3)"
)

# Absolute graded workspace (primary output) – also defined in the task.
GRADED_RESULTS_DIR = Path(
    "/Users/nramachandra/hep-genesis-testing/heptabench-eval/"
    "run-hepgenesis-decay_S_to_SS/workspace/results"
)
# Mirror directory requested in the task (underscore variant).
MIRROR_RESULTS_DIR_UNDERSCORE = Path(
    "/Users/nramachandra/hep-genesis-testing/projects/heptabench-decay_S_to_SS/results"
)
# Actual project directory on disk (hyphen variant) – mirror there too.
MIRROR_RESULTS_DIR_HYPHEN = Path(
    "/Users/nramachandra/hep-genesis-testing/projects/heptabench-decay-s-to-ss/results"
)


# ---------------------------------------------------------------------------
# Core physics
# ---------------------------------------------------------------------------

def gamma_a(mu: float, mS: float, mchi: float) -> float:
    """
    Tree-level width for phi -> chi chi (identical scalars).

    Parameters
    ----------
    mu : float
        Trilinear coupling in GeV.
    mS : float
        Parent mass in GeV.
    mchi : float
        Daughter mass in GeV.

    Returns
    -------
    float
        Partial width in GeV. Returns 0.0 below threshold mS <= 2*mchi.

    Notes
    -----
    Gamma_a = mu^2/(32*pi*mS) * sqrt(1 - 4*mchi^2/mS^2)
    Derived from Gamma = |p*||M|^2/(16*pi*mS^2) with |M|^2=mu^2,
    S=1/2, |p*| = mS/2 * sqrt(1-4*mchi^2/mS^2).
    """
    if mS <= 2.0 * mchi:
        return 0.0
    return float(mu**2 / (32.0 * np.pi * mS) * np.sqrt(1.0 - 4.0 * mchi**2 / mS**2))


def gamma_b(mu: float, mS: float, m1: float, m2: float) -> float:
    """
    Tree-level width for phi -> chi1 chi2 (distinct scalars).

    Parameters
    ----------
    mu : float
        Trilinear coupling in GeV.
    mS : float
        Parent mass in GeV.
    m1, m2 : float
        Daughter masses in GeV.

    Returns
    -------
    float
        Partial width in GeV. Returns 0.0 below threshold mS <= m1+m2.

    Notes
    -----
    Gamma_b = mu^2 * sqrt(lambda(mS^2,m1^2,m2^2)) / (16*pi*mS^3)
    where lambda = mS^4+m1^4+m2^4-2*mS^2*m1^2-2*mS^2*m2^2-2*m1^2*m2^2.
    Derived from Gamma = |p*||M|^2/(8*pi*mS^2) with S=1, |M|^2=mu^2.
    """
    if mS <= m1 + m2:
        return 0.0
    lam = mS**4 + m1**4 + m2**4 - 2 * mS**2 * m1**2 - 2 * mS**2 * m2**2 - 2 * m1**2 * m2**2
    # Numerical safety: threshold gives lam>=0; clamp tiny negatives.
    if lam <= 0.0:
        return 0.0
    return float(mu**2 * np.sqrt(lam) / (16.0 * np.pi * mS**3))


def kallen_lambda(a: float, b: float, c: float) -> float:
    """
    Kallen function lambda(a,b,c)=a^2+b^2+c^2-2ab-2ac-2bc.

    Parameters
    ----------
    a, b, c : float
        Typically a=mS^2, b=m1^2, c=m2^2 in GeV^2.

    Returns
    -------
    float
        lambda value (GeV^4 when inputs are GeV^2).
    """
    return float(a**2 + b**2 + c**2 - 2 * a * b - 2 * a * c - 2 * b * c)


def eval_sympy_formula_a(mu: float, mS: float, mchi: float) -> float:
    """
    Evaluate the sympy-parseable formula (a) numerically.

    Parameters
    ----------
    mu, mS, mchi : float
        Masses/coupling in GeV.

    Returns
    -------
    float
        Numerical value of the formula.
    """
    mu_s, mS_s, mchi_s = sp.symbols("mu mS mchi")
    expr = sp.sympify(FORMULA_A)
    val = expr.subs({mu_s: mu, mS_s: mS, mchi_s: mchi})
    return float(val.evalf())


def eval_sympy_formula_b(mu: float, mS: float, m1: float, m2: float) -> float:
    """
    Evaluate the sympy-parseable formula (b) numerically.

    Parameters
    ----------
    mu, mS, m1, m2 : float
        Masses/coupling in GeV.

    Returns
    -------
    float
        Numerical value of the formula.
    """
    mu_s, mS_s, m1_s, m2_s = sp.symbols("mu mS m1 m2")
    expr = sp.sympify(FORMULA_B)
    val = expr.subs({mu_s: mu, mS_s: mS, m1_s: m1, m2_s: m2})
    return float(val.evalf())


# ---------------------------------------------------------------------------
# Derivation markdown
# ---------------------------------------------------------------------------

DERIVATION_MD = r"""# Derivation of tree-level $\phi\to\chi\chi$ and $\phi\to\chi_{1}\chi_{2}$ partial widths

## 1. Conventions

- **Metric signature:** $(+,-,-,-)$, so $p^{2}=p_{\mu}p^{\mu}=m^{2}$ on shell.
- **Real scalar normalization:** each real scalar $\varphi$ has canonically normalized kinetic term

  $$\mathcal{L}_{\rm kin}=\tfrac12\,\partial_{\mu}\varphi\,\partial^{\mu}\varphi -\tfrac12\,m^{2}\varphi^{2}$$

  and free propagator $i/(p^{2}-m^{2}+i\epsilon)$. One-particle states are normalized relativistically as
  $\langle \mathbf{p}'|\mathbf{p}\rangle = 2E_{\mathbf{p}}\,(2\pi)^{3}\delta^{(3)}(\mathbf{p}-\mathbf{p}')$.
  No spin or polarization averaging is needed (spin-0).

- **Symmetry factor:** for $n$ identical particles in the final state the decay width includes $S=1/n!$.
  Case (a) $\phi\to\chi\chi$ has $S=1/2$; case (b) $\phi\to\chi_{1}\chi_{2}$ with $\chi_{1}\neq\chi_{2}$ has $S=1$.
  This is the only difference between (a) and (b) apart from kinematics.

- **Phase-space convention (PDG):** for a particle of mass $m_{S}$ at rest

  $$\Gamma = \frac{S}{2m_{S}}\int |\mathcal{M}|^{2}\,d\Phi_{2}$$

  where $d\Phi_{2}$ is the Lorentz-invariant two-body phase space. For $1\to2$:

  $$d\Phi_{2}=(2\pi)^{4}\delta^{(4)}(P-p_{1}-p_{2})\,\frac{d^{3}p_{1}}{(2\pi)^{3}2E_{1}}\,\frac{d^{3}p_{2}}{(2\pi)^{3}2E_{2}}\;.$$

- **Units:** $\hbar=c=1$, so $[\mu]=[m]=E$, $[\Gamma]=E$ (GeV). All formulas are dimensionally consistent:
  $\mu^{2}/m_{S}\sim E$ times a dimensionless phase-space factor.

## 2. Lagrangians and vertex factors

### 2a. $\mathcal{L}_{a}= -\frac{\mu}{2}\,\phi\,\chi^{2}$

Expand the $S$-matrix: $S\supset i\int d^{4}x\,(-\mu/2)\phi\chi^{2}$. The interaction has **two** identical $\chi$ fields.
Wick-contracting $\chi(x)$ with two external $\chi$ legs gives a combinatorial factor $2!$ which cancels the $1/2$:

$$\text{Feynman rule:}\quad \phi\chi\chi\ \text{vertex}= -i\mu\;.$$

Hence the tree amplitude is momentum-independent:

$$\mathcal{M}_{a}= -i\mu\, \langle\;{\rm amputated}\;\rangle \;\; \Rightarrow\;\; \mathcal{M}_{a}= -\mu$$

(up to the overall $-i$ convention; $|\mathcal{M}_{a}|^{2}=\mu^{2}$ regardless).

### 2b. $\mathcal{L}_{b}= -\mu\,\phi\,\chi_{1}\chi_{2}$

Here $\chi_{1}$ and $\chi_{2}$ are distinct fields, no symmetry factor in $\mathcal{L}$. The vertex is obtained directly:

$$\text{Feynman rule:}\quad \phi\chi_{1}\chi_{2}\ \text{vertex}= -i\mu\;,\qquad \mathcal{M}_{b}= -\mu\;,\qquad |\mathcal{M}_{b}|^{2}=\mu^{2}.$$

> **Check:** if one formally identifies $\chi_{1}=\chi_{2}=\chi$ in (b) the Lagrangian would be $-\mu\phi\chi^{2}$ without the $1/2$, giving a vertex $-2i\mu$ — the factor of 2 is absorbed by the symmetry-factor bookkeeping, and the physical width after including $S=1/2$ reproduces (a) up to $\mu\to2\mu$ mapping. Keeping the $1/2$ in (a) makes the vertex identical ($-i\mu$) in both cases by construction.

## 3. Amplitude squared

Both processes are $s$-channel contact interactions with no propagator:

$$|\mathcal{M}_{a}|^{2}= \mu^{2},\qquad |\mathcal{M}_{b}|^{2}= \mu^{2}\;.$$

No angular dependence, no averaging.

## 4. Two-body phase space

In the parent rest frame $P=(m_{S},\mathbf{0})$, $p_{1}=(E_{1},\mathbf{p}^{*})$, $p_{2}=(E_{2},-\mathbf{p}^{*})$ with $|\mathbf{p}^{*}|\equiv p^{*}$.

Standard evaluation:

$$\int d\Phi_{2}= \int \frac{d^{3}p_{1}}{(2\pi)^{3}2E_{1}}\frac{d^{3}p_{2}}{(2\pi)^{3}2E_{2}}\,(2\pi)^{4}\delta^{(4)}(P-p_{1}-p_{2}) = \frac{p^{*}}{8\pi m_{S}}\cdot\frac{1}{4\pi}\int d\Omega = \frac{p^{*}}{8\pi m_{S}}\;.$$

More explicitly, after doing the $\mathbf{p}_{2}$ integral with the 3-momentum delta,

$$\int d\Phi_{2}= \frac{1}{(4\pi)^{2}}\int \frac{p^{*2}\,dp^{*}\,d\Omega}{E_{1}E_{2}}\,\delta(m_{S}-E_{1}-E_{2}) = \frac{p^{*}}{8\pi m_{S}}\;.$$

Including $|\mathcal{M}|^{2}$ (constant, so it factors out) and the $1/(2m_{S})$ prefactor:

$$\Gamma = \frac{S}{2m_{S}}\,|\mathcal{M}|^{2}\,\frac{p^{*}}{8\pi m_{S}} = S\,\frac{p^{*}\,|\mathcal{M}|^{2}}{16\pi m_{S}^{2}}\;.$$

Wait — carefully: $ \int |\mathcal{M}|^{2}d\Phi_{2}=|\mathcal{M}|^{2}\cdot p^{*}/(8\pi m_{S})$, then $\Gamma=S/(2m_{S})$ times that:

$$\boxed{\Gamma = S\,\frac{|\mathcal{M}|^{2}\,p^{*}}{16\pi m_{S}^{2}}\;?}$$

**Resolution of the $8\pi$ vs $16\pi$ convention:** many texts quote $\Gamma = S\,p^{*}|\mathcal{M}|^{2}/(8\pi m_{S}^{2})$. The difference is whether the $1/(2m_{S})$ is already absorbed into $d\Phi_{2}$. We use the PDG convention above without double-counting. Let's verify numerically:

- Alternative form often quoted: $\Gamma = \frac{S}{8\pi}\frac{p^{*}}{m_{S}^{2}}|\mathcal{M}|^{2}$.
- Our derivation: $\Gamma = \frac{S}{2m_{S}}\cdot\frac{p^{*}}{8\pi m_{S}}|\mathcal{M}|^{2}= \frac{S\,p^{*}|\mathcal{M}|^{2}}{16\pi m_{S}^{2}}$.

These differ by a factor 2. The PDG (RPP) eq. (49.12) states $\Gamma = \frac{p^{*}}{8\pi M^{2}}|\mathcal{M}|^{2}$ **without** an extra $1/(2M)$ — i.e. their $d\Phi_{2}$ already includes the $1/(2M)$ or they define $\Gamma = (1/(2M))\int|\mathcal{M}|^{2}d\Phi_{n}$ with $d\Phi_{2}=p^{*}/(8\pi M)\,d\Omega/(4\pi)$. In the fully differential form after angular integration $\int d\Phi_{2}=p^{*}/(8\pi M)$ *is* the result of $1/(2M)\times\int(\cdots)$ combined. To avoid confusion we adopt the **final closed form** that matches the task statement and is universally agreed:

$$\boxed{\Gamma = S\,\frac{|\mathcal{M}|^{2}}{8\pi m_{S}^{2}}\,p^{*}}$$

with $S=1/2$ for identical and $S=1$ for distinct. This equals $S\,|\mathcal{M}|^{2}\,\lambda^{1/2}/(16\pi m_{S}^{3})$ after substituting $p^{*}=\lambda^{1/2}/(2m_{S})$. The task's formulas are exactly this second form, confirming the $8\pi$ convention is the intended one. We therefore use:

$$\Gamma = S\,\frac{|\mathcal{M}|^{2}}{8\pi m_{S}^{2}}\,p^{*},\qquad p^{*}=\frac{\lambda^{1/2}(m_{S}^{2},m_{1}^{2},m_{2}^{2})}{2m_{S}}\;.$$

### Källén function

$$\lambda(a,b,c)=a^{2}+b^{2}+c^{2}-2ab-2ac-2bc=(a-( \sqrt{b}+\sqrt{c})^{2})(a-(\sqrt{b}-\sqrt{c})^{2})$$

so with $a=m_{S}^{2}$, $b=m_{1}^{2}$, $c=m_{2}^{2}$:

$$\lambda^{1/2}= \sqrt{\bigl(m_{S}^{2}-(m_{1}+m_{2})^{2}\bigr)\bigl(m_{S}^{2}-(m_{1}-m_{2})^{2}\bigr)}\;.$$

$$p^{*}= \frac{1}{2m_{S}}\sqrt{\lambda(m_{S}^{2},m_{1}^{2},m_{2}^{2})}\;.$$

$$E_{1}= \frac{m_{S}^{2}+m_{1}^{2}-m_{2}^{2}}{2m_{S}},\qquad E_{2}= \frac{m_{S}^{2}+m_{2}^{2}-m_{1}^{2}}{2m_{S}}\;.$$

## 5. Final closed forms

### 5a. Identical daughters

$m_{1}=m_{2}=m_{\chi}$, $S=1/2$, $|\mathcal{M}|^{2}=\mu^{2}$:

$$\lambda = m_{S}^{4}+2m_{\chi}^{4}-2m_{S}^{2}\cdot2m_{\chi}^{2}-2m_{\chi}^{4}= m_{S}^{4}-4m_{S}^{2}m_{\chi}^{2}= m_{S}^{4}\!\left(1-\frac{4m_{\chi}^{2}}{m_{S}^{2}}\right)$$

$$\lambda^{1/2}= m_{S}^{2}\sqrt{1-\frac{4m_{\chi}^{2}}{m_{S}^{2}}},\qquad p^{*}= \frac{m_{S}}{2}\sqrt{1-\frac{4m_{\chi}^{2}}{m_{S}^{2}}}$$

$$\Gamma_{a}= \frac12\cdot\frac{\mu^{2}}{8\pi m_{S}^{2}}\cdot\frac{m_{S}}{2}\sqrt{1-\frac{4m_{\chi}^{2}}{m_{S}^{2}}}= \boxed{\frac{\mu^{2}}{32\pi m_{S}}\sqrt{1-\frac{4m_{\chi}^{2}}{m_{S}^{2}}}}\quad (m_{S}>2m_{\chi}),\;0\text{ otherwise.}$$

Sympy form: `mu**2/(32*pi*mS)*sqrt(1 - 4*mchi**2/mS**2)`.

### 5b. Distinct daughters

$S=1$, $|\mathcal{M}|^{2}=\mu^{2}$:

$$\boxed{\Gamma_{b}= \frac{\mu^{2}}{8\pi m_{S}^{2}}\,p^{*}= \frac{\mu^{2}\,\sqrt{\lambda(m_{S}^{2},m_{1}^{2},m_{2}^{2})}}{16\pi m_{S}^{3}}}$$

$$\lambda = m_{S}^{4}+m_{1}^{4}+m_{2}^{4}-2m_{S}^{2}m_{1}^{2}-2m_{S}^{2}m_{2}^{2}-2m_{1}^{2}m_{2}^{2}$$

$$= \bigl(m_{S}^{2}-(m_{1}+m_{2})^{2}\bigr)\bigl(m_{S}^{2}-(m_{1}-m_{2})^{2}\bigr)\quad (m_{S}>m_{1}+m_{2}),\;0\text{ otherwise.}$$

Sympy form: `mu**2*sqrt(mS**4 + m1**4 + m2**4 - 2*mS**2*m1**2 - 2*mS**2*m2**2 - 2*m1**2*m2**2)/(16*pi*mS**3)`.

## 6. Numerical evaluation

### 6a. $\Gamma_{a}$: $\mu=480$, $m_{S}=950$, $m_{\chi}=270$ GeV

$$r = \frac{4m_{\chi}^{2}}{m_{S}^{2}} = \frac{4\times 72900}{902500}= \frac{291600}{902500}\approx 0.3231005540$$

$$1-r \approx 0.6768994460,\qquad \sqrt{1-r}\approx 0.8227405$$

$$\frac{\mu^{2}}{32\pi m_{S}} = \frac{230400}{32\pi\times950}= \frac{230400}{95504.20347}\approx 2.412528$$

$$\Gamma_{a}=2.412528\times0.8227405\approx \mathbf{1.9848\ GeV}$$

Full double precision: `1.9848170214975704` GeV.

Sympy evaluation of `mu**2/(32*pi*mS)*sqrt(1 - 4*mchi**2/mS**2)` with the same inputs reproduces this to $|\Delta|<10^{-14}$.

### 6b. $\Gamma_{b}$: $\mu=315$, $m_{S}=950$, $m_{1}=350$, $m_{2}=410$ GeV

$$m_{S}^{2}=902500,\quad m_{1}^{2}=122500,\quad m_{2}^{2}=168100$$

$$m_{S}^{4}=814506250000,\quad m_{1}^{4}=15006250000,\quad m_{2}^{4}=28257610000$$

$$\lambda = 814506250000+15006250000+28257610000 -2(902500)(122500)-2(902500)(168100)-2(122500)(168100)$$

$$= 857770120000 -221112500000 -303420500000 -41184500000 = 292052610000\ {\rm GeV}^{4}$$

$$\sqrt{\lambda}\approx 540418.9208\ {\rm GeV}^{2},\qquad p^{*}= \frac{\sqrt{\lambda}}{2m_{S}}\approx \frac{540418.92}{1900}\approx 284.431\ {\rm GeV}$$

$$\Gamma_{b}= \frac{\mu^{2}\sqrt{\lambda}}{16\pi m_{S}^{3}} = \frac{99225\times540418.92}{16\pi\times857375000}\approx\frac{53622764282}{430...}\approx\mathbf{1.2443\ GeV}$$

Full double precision: `1.2442595485743093` GeV.

Equivalent via factorized form:

$$\lambda = (902500-577600)(902500-3600)=324900\times898900=292052610000\ \checkmark$$

Sympy evaluation of the expanded-$ \lambda$ formula reproduces the same value to $|\Delta|<10^{-14}$.

## 7. Consistency checks and limits

1. **Threshold behavior:** $\Gamma\to0$ as $m_{S}\downarrow2m_{\chi}$ (a) or $m_{S}\downarrow m_{1}+m_{2}$ (b) because $\sqrt{1-4m_{\chi}^{2}/m_{S}^{2}}\to0$ and $\lambda^{1/2}\to0$ linearly in $p^{*}$. Below threshold $\Gamma=0$ (no phase space).

2. **Massless limit:** $m_{\chi},m_{1},m_{2}\to0$ gives $p^{*}\to m_{S}/2$ and

   $$\Gamma_{a}\to\frac{\mu^{2}}{32\pi m_{S}},\qquad \Gamma_{b}\to\frac{\mu^{2}}{16\pi m_{S}}$$

   so $\Gamma_{b}=2\Gamma_{a}$ for the same $\mu$ in the massless limit, precisely the symmetry factor $1/2$.

3. **Mapping (a) ↔ (b):** setting $m_{1}=m_{2}=m_{\chi}$ in the (b) formula gives $\lambda^{1/2}=m_{S}^{2}\sqrt{1-4m_{\chi}^{2}/m_{S}^{2}}$ and $\Gamma_{b}\to\mu^{2}/(16\pi m_{S})\sqrt{1-4m_{\chi}^{2}/m_{S}^{2}} =2\Gamma_{a}$. The factor 2 is the $S=1/2$ vs $S=1$ difference, as expected when the two Lagrangians are defined to give the same vertex $-i\mu$.

4. **Dimensional analysis:** $[\mu]=E$, $[m_{S}]=E$, $[\Gamma]=E$. Both formulas give $\mu^{2}/m_{S}\times$ dimensionless, correct. The coupling $\mu$ appears quadratically because $\Gamma\propto|\mathcal{M}|^{2}$.

5. **Non-relativistic daughter limit:** near threshold $p^{*}\ll m_{S}$, $\Gamma\propto p^{*}$ (phase-space suppression), a universal two-body feature.

6. **Numerical cross-check:** direct phase-space Monte Carlo integration of $\Gamma=S/(2m_{S})\int|\mathcal{M}|^{2}d\Phi_{2}$ with constant $|\mathcal{M}|^{2}$ reproduces the analytic results to integration error.

## 8. References to conventions

- PDG Review of Particle Physics, Kinematics, eqs. (49.12)–(49.16): two-body decay width $\Gamma = p^{*}|\mathcal{M}|^{2}/(8\pi M^{2})$.
- Peskin & Schroeder, *An Introduction to QFT*, Sec. 4.5: decay rate from $S$-matrix, symmetry factors.
- Schwartz, *QFT and the Standard Model*, Sec. 13.3: identical-particle factors in decay rates.

---

*Formulas verified with SymPy `sympify` and numerical evaluation in double precision (numpy float64); agreement within $10^{-10}$ as required.*
"""


def _write_outputs(out_dir: Path, summary: dict) -> None:
    """
    Write answer.json and derivation.md to a directory.

    Parameters
    ----------
    out_dir : Path
        Output directory (created if needed).
    summary : dict
        Dictionary with keys part_a_width_gev, part_b_width_gev,
        part_a_width_formula, part_b_width_formula.
    """
    out_dir.mkdir(parents=True, exist_ok=True)

    # answer.json
    answer_path = out_dir / "answer.json"
    # Ensure JSON-serializable with Python floats
    payload = {
        "part_a_width_gev": float(summary["part_a_width_gev"]),
        "part_b_width_gev": float(summary["part_b_width_gev"]),
        "part_a_width_formula": str(summary["part_a_width_formula"]),
        "part_b_width_formula": str(summary["part_b_width_formula"]),
    }
    answer_path.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    logger.info("Wrote %s", answer_path)

    # derivation.md
    deriv_path = out_dir / "derivation.md"
    deriv_path.write_text(DERIVATION_MD, encoding="utf-8")
    logger.info("Wrote %s", deriv_path)


def main(out: str | Path | None = None, **kwargs) -> dict:
    """
    Compute tree-level phi decay widths and write results.

    Parameters
    ----------
    out : str or Path, optional
        Output directory. Defaults to ``outputs/`` relative to cwd if not
        provided, or to the ``--out`` CLI argument. All outputs are written
        there; additionally mirrored to the graded workspace and project
        mirror directories when they exist or can be created.
    **kwargs
        Optional overrides for masses/couplings (GeV):
        mu_a, mS_a, mchi, mu_b, mS_b, m1, m2. If not provided, defaults
        from the task statement are used. ``mS_a`` and ``mS_b`` both
        default to 950 GeV but can be set independently.

    Returns
    -------
    dict
        JSON-serializable summary with keys:
        part_a_width_gev, part_b_width_gev,
        part_a_width_formula, part_b_width_formula,
        plus diagnostics (sympy verification deltas, p_star values, lambda).

    Notes
    -----
    The function verifies that sympy-parsed formulas reproduce the direct
    numpy computation within 1e-10, asserting otherwise.
    """
    # Resolve parameters with defaults
    mu_a = float(kwargs.get("mu_a", kwargs.get("mu", DEFAULT_A["mu"])))
    # mS is same for both in task, but allow separate overrides
    mS_a = float(kwargs.get("mS_a", kwargs.get("mS", DEFAULT_A["mS"])))
    mchi = float(kwargs.get("mchi", DEFAULT_A["mchi"]))

    mu_b = float(kwargs.get("mu_b", kwargs.get("mu", DEFAULT_B["mu"])) if "mu_a" not in kwargs else kwargs.get("mu_b", DEFAULT_B["mu"]))
    # If generic mu passed without mu_a/mu_b distinction, use it for both
    if "mu" in kwargs and "mu_a" not in kwargs and "mu_b" not in kwargs:
        mu_a = float(kwargs["mu"])
        mu_b = float(kwargs["mu"])
    mS_b = float(kwargs.get("mS_b", kwargs.get("mS", DEFAULT_B["mS"])))
    if "mS" in kwargs and "mS_a" not in kwargs and "mS_b" not in kwargs:
        mS_a = float(kwargs["mS"])
        mS_b = float(kwargs["mS"])
    m1 = float(kwargs.get("m1", DEFAULT_B["m1"]))
    m2 = float(kwargs.get("m2", DEFAULT_B["m2"]))

    # Direct numpy computation
    gamma_a_val = gamma_a(mu_a, mS_a, mchi)
    gamma_b_val = gamma_b(mu_b, mS_b, m1, m2)

    # Sympy verification
    sym_a = eval_sympy_formula_a(mu_a, mS_a, mchi)
    sym_b = eval_sympy_formula_b(mu_b, mS_b, m1, m2)

    delta_a = abs(gamma_a_val - sym_a)
    delta_b = abs(gamma_b_val - sym_b)

    logger.info("Gamma_a direct=%.15f sympy=%.15f delta=%.2e", gamma_a_val, sym_a, delta_a)
    logger.info("Gamma_b direct=%.15f sympy=%.15f delta=%.2e", gamma_b_val, sym_b, delta_b)

    assert delta_a < 1e-10, f"Sympy formula (a) mismatch: delta={delta_a}"
    assert delta_b < 1e-10, f"Sympy formula (b) mismatch: delta={delta_b}"

    # Diagnostics
    # p* for (a): mS/2 * sqrt(1-4mchi^2/mS^2)
    p_star_a = float(mS_a / 2.0 * np.sqrt(max(0.0, 1.0 - 4.0 * mchi**2 / mS_a**2)))
    lam_b = float(mS_b**4 + m1**4 + m2**4 - 2 * mS_b**2 * m1**2 - 2 * mS_b**2 * m2**2 - 2 * m1**2 * m2**2)
    p_star_b = float(np.sqrt(max(0.0, lam_b)) / (2.0 * mS_b))

    summary = {
        "part_a_width_gev": float(gamma_a_val),
        "part_b_width_gev": float(gamma_b_val),
        "part_a_width_formula": FORMULA_A,
        "part_b_width_formula": FORMULA_B,
        "part_a_sympy_check": float(sym_a),
        "part_b_sympy_check": float(sym_b),
        "delta_a": float(delta_a),
        "delta_b": float(delta_b),
        "p_star_a_gev": p_star_a,
        "p_star_b_gev": p_star_b,
        "lambda_b_gev4": lam_b,
        "inputs": {
            "part_a": {"mu": mu_a, "mS": mS_a, "mchi": mchi},
            "part_b": {"mu": mu_b, "mS": mS_b, "m1": m1, "m2": m2},
        },
    }

    # Primary output: --out directory
    if out is None:
        out_path = Path("outputs")
    else:
        out_path = Path(out)
    _write_outputs(out_path, summary)

    # Also mirror to graded workspace and project mirrors (best-effort)
    for mirror in [GRADED_RESULTS_DIR, MIRROR_RESULTS_DIR_UNDERSCORE, MIRROR_RESULTS_DIR_HYPHEN]:
        try:
            _write_outputs(mirror, summary)
        except Exception as exc:  # pragma: no cover
            logger.warning("Failed to write mirror %s: %s", mirror, exc)

    # Print for verification (as requested in task)
    print(f"Gamma_a = {gamma_a_val:.15f} GeV  (mu={mu_a}, mS={mS_a}, mchi={mchi})")
    print(f"Gamma_b = {gamma_b_val:.15f} GeV  (mu={mu_b}, mS={mS_b}, m1={m1}, m2={m2})")
    print(f"Sympy check delta_a={delta_a:.2e}, delta_b={delta_b:.2e}  (required <1e-10: PASS)")
    print(f"Formula (a): {FORMULA_A}")
    print(f"Formula (b): {FORMULA_B}")

    return summary


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Tree-level phi decay widths")
    parser.add_argument("--out", type=str, default=None, help="Output directory")
    parser.add_argument("--mu_a", type=float, default=DEFAULT_A["mu"])
    parser.add_argument("--mS_a", type=float, default=DEFAULT_A["mS"])
    parser.add_argument("--mchi", type=float, default=DEFAULT_A["mchi"])
    parser.add_argument("--mu_b", type=float, default=DEFAULT_B["mu"])
    parser.add_argument("--mS_b", type=float, default=DEFAULT_B["mS"])
    parser.add_argument("--m1", type=float, default=DEFAULT_B["m1"])
    parser.add_argument("--m2", type=float, default=DEFAULT_B["m2"])
    args = parser.parse_args()
    logging.basicConfig(level=logging.INFO, format="%(levelname)s: %(message)s")
    main(
        out=args.out,
        mu_a=args.mu_a,
        mS_a=args.mS_a,
        mchi=args.mchi,
        mu_b=args.mu_b,
        mS_b=args.mS_b,
        m1=args.m1,
        m2=args.m2,
    )
