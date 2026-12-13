# Order and mode screen · design basis

**Decision.** Should the pilot treat the initial structural peak as fixed when screening a rotation-linked feature? The reference and production observations would still require matched geometry, RPM records, a usable time window and blind optical mean VB. This screen concerns possible frequency overlap only.

## Inputs and counterfactual

- [Li et al. (2023)](https://www.mdpi.com/2076-3417/13/23/12611), **Table 1**, give Q235, initial diameter 22 mm, length 215 mm, E = 200 GPa and density 7850 kg/m³. Table 2 gives 1080 rev/min. Section 5 gives a 3200 Hz on-rotor sample rate and describes a final diameter near 12 mm. Figure 9 lists radial support stiffnesses 0, 100000, 600000 and 1400000 N/m. Sections 4.3–4.5 vary support and axial load. In §5.2 a first peak falls and then rises with thinning in their supported configuration. Section 5.1 characterizes machine components separately (C21).
- Our **hypothetical** shaft uses the full length as a uniform free span, no axial load, an ideal clamp and a nonnegative, constant transverse spring at the opposite end. Each solve represents an entire uniform shaft. Use 1080 rev/min only as the starting value, then impose constant surface speed. Li's fixed-RPM study did not run this sweep. Take 12 mm as a round stress endpoint. Use the 1600 Hz Nyquist frequency only to bound the order grid. Excitation, sensor transfer, usable bandwidth, damping, contact and actual modal identity remain unknown.
- The three additional diameter fractions come from [committed public ranges](../../../reference-speed-rpm/runs/2026-12-12-01-rotation/rotation.json) (C53, C55, C56). For each edge form r = min(I − 2 ap) / max(I − 2 ap), ap = 1.6 mm. Check against listed rotation at Vc = 230 m/min. Apply only r to the model shaft. Nothing establishes the beam length, support, material, measured modes or constant-speed control for these public rows. The two narrow ranges are conditional examples selected before this sweep, not independent trials. No external records are paired across studies.

## Governing model

For a uniform shaft let I = πD⁴/64 be second moment of area (distinct from the workbook diameter above), A = πD²/4, K the tip stiffness and L the span. In the unloaded Euler–Bernoulli model EI y'''' = ρA ω² y. At x = 0 set displacement and slope to zero. At x = L set moment to zero and EI y''' = K y. The two admissible basis functions are cosh(zx/L) − cos(zx/L) and sinh(zx/L) − sin(zx/L). Setting the tip determinant to zero gives

$$1+\cos z\cosh z+\frac{KL^3}{EI z^3}(\sin z\cosh z-\cos z\sinh z)=0,\qquad
f(D)=\frac{z_1^2}{2\pi L^2}\sqrt{\frac{EI}{\rho A}}.$$

The first eigenvalue increases from the free-tip limit to the pinned-tip limit as K increases. The Rayleigh minimum increases when a nonnegative spring term is added, and restricting trial functions to zero tip displacement bounds it above. The free and pinned lower roots are inside (1.8, 4), with the second free root above 4. Use bisection only on the fundamental branch. In the free case f scales directly with D. A fixed machine frequency is a separate comparator.

## Why endpoint ratios suffice under these assumptions

Let r = D / D₀ and q = (k n/60)/f(D), with constant surface speed so n = n₀/r. For any nonzero admissible displacement y the Rayleigh quotient for D²ω² has the form

$$D^2\omega_1^2=\min_y\frac{(E\pi/64)D^4\int_0^L(y'')^2\,dx+K y(L)^2}
{(\rho\pi/4)\int_0^L y^2\,dx}.$$

When D changes to rD₀, both nonnegative terms together lie between r⁴ and 1 times their initial sum for every shape. The inequalities survive minimization, even if the minimizing shape changes. Thus r² ≤ D f(D)/(D₀ f₀) ≤ 1, so **q₀ ≤ q ≤ q₀/r²**. The same argument on any subinterval proves monotonicity of q as D falls. The mode frequency alone need not be monotonic. The fixed comparator ends at q₀/r.

The closest fractional separation from coincidence on any continuous ratio interval [a,b] is max(0, 1 − b, a − 1). The largest possible interval above gives a conservative screen from one initial frequency and a diameter ratio. An overlap in the envelope means the model cannot rule out overlap. It gives no amplitude, chatter probability or evidence that a given order is present. A real series can skip intermediate diameters. A stepped workpiece, preload, moving support, a different speed law, changing overhang or a different mode can invalidate the bound.

[Stepan et al. (2017)](https://doi.org/10.1016/j.cirp.2017.04.054) already model material removal along a flexible turning workpiece and compare stability with experiments. [Li et al.](https://doi.org/10.3390/app132312611) already study the diameter and support interaction. The open issue for this proposal is how much screening an initial measurement can justify before a paired wear comparison. Neither a new vibration law nor priority for that comparison is claimed.
