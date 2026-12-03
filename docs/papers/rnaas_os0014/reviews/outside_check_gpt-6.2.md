# Independent check of the ingress speed

I used the supplied DR4 epoch CSV, the stellar parameters and the ground-based summary in the request. The external references supply atmosphere models and Gaia field definitions. All event measurements below come from the supplied inputs.

**Bottom line.** The single-star radius is about **\(1.17\pm0.09\,R_\odot\)**. Over **4.2282 hours**, the G-band flux dropped by **16.73% of the normal stellar flux**. A time-independent passive opacity pattern translating across this stellar disk requires at least **13.0 km/s** from the G-band difference alone. Using both G flux levels gives **13.4 km/s** for an arbitrary within-G grey mask and **13.9 km/s** for an opaque straight edge. BP independently gives a **13.9 km/s** difference-only floor if its two fluxes are reliable. These numbers scale linearly with the adopted radius. The measurement is of relative projected motion. The data permit zero center-of-mass speed for the body during this interval if stellar motion or opacity evolution accounts for the change.

## 1. Stellar radius

Using the DR3 magnitude as supplied, the inverse parallax gives \(d=1000/2.347=426.08\) pc. The distance modulus is \(5\log_{10}(426.08/10)=8.1474\) and the extinction-corrected absolute magnitude is \(M_G=12.455-8.1474-0.17=4.1376\). The solar-metallicity, unreddened MARCS grid gives \(BC_G=+0.1015\) at 6007 K and \(\log g=4.28\), and \(+0.0906\) at 5772 K and \(\log g_\odot=4.438\), by local bilinear interpolation. I use the differential correction on the Gaia DR3 solar zero point, \(BC_G=0.080+(0.1015-0.0906)=+0.0909\). Using the raw \(+0.1015\) instead would lower the radius by 0.49%. [Casagrande and VandenBerg MARCS tables](https://github.com/casaluca/bolometric-corrections) · [Gaia DR3 Apsis methods and solar zero point](https://doi.org/10.1051/0004-6361/202243688)

\[
M_{\rm bol}=4.2285,\qquad
L/L_\odot=10^{0.4(4.74-4.2285)}=1.602,\qquad
R/R_\odot=\sqrt{1.602}(5772/6007)^2=1.1685.
\]

This is \(8.13\times10^5\) km, or an angular radius of \(12.75~\mu\)as. Substituting the pre-event DR4 median magnitude changes \(R\) by \(-0.69\%\) if placed on the same photometric scale. From gravity, \(R/R_\odot=\sqrt{(M/M_\odot)10^{4.438-4.28}}=1.26\) for \(1.1\,M_\odot\). The luminosity radius and an assumed \(1.1\,M_\odot\) would predict \(\log g=4.34\), 0.06 dex above the supplied value.

No parameter errors or covariance were supplied. An illustrative uncertainty budget is 0.04 mas in parallax including possible systematics, 150 K in temperature, 0.10 mag in \(A_G\), 0.04 mag in \(BC_G\), and 0.02 mag in the input G magnitude. Using
\[
\delta\ln R=-\delta\ln\varpi-2\delta\ln T
 +0.2\ln(10)(\delta A_G-\delta G-\delta BC_G)
\]
gives 7.3% in quadrature, rounded to \(0.09\,R_\odot\). This is an uncertainty estimate conditional on a single normal photosphere. Unresolved light and biased stellar parameters can shift it by more. **I have moderate confidence in the uncertainty and high confidence that a single G dwarf with the supplied parameters is near \(1.2\,R_\odot\).**

## 2. Two-transit speed floor

### Photometry

I used \(f=F/F_0=10^{-0.4(m-m_0)}\) separately in each band. There are 46 rows, with 18 pre-57800 G measurements and 17 each in BP and RP. The baseline medians are 12.469935, 12.789102 and 11.977784 mag in G, BP and RP respectively.

| MJD from G | G mag | G \(f\) | BP mag | BP \(f\) | RP mag | RP \(f\) |
|---|---:|---:|---:|---:|---:|---:|
| 57832.86771131 | 12.744967 | 0.776224 | 13.195924 | 0.687498 | — | — |
| 57833.04388625 | 13.008486 | 0.608947 | 13.528656 | 0.506032 | 12.320544 | 0.729283 |

The separation is \(0.176174939\) d, or \(15{,}221.5\) s. The G flux difference is \(0.167277F_0\), with a formal propagated error of \(0.001273F_0\) at fixed baseline. The magnitude change is 0.263519 mag, or a 21.55% loss relative to the first transit. Dividing the raw flux difference by the pre-event median raw flux gives 0.167277 as well. BP loses \(0.181465F_{{\rm BP},0}\) with formal error 0.001635. Its two observations are each about 29.4 s after G, and their separation differs from the G interval by 0.07 s. RP is measured once during ingress, about 37 s after the second G observation.

### A bound for every fixed translating opacity map

Let \(I(\boldsymbol x)\ge0\) be the static stellar intensity per projected area, zero outside the disk, normalized to unit total flux. Let \(0\le A(\boldsymbol x)\le1\) be the fraction absorbed or otherwise removed from the beam at that position in a common screen plane. Choose coordinates fixed to the screen, with the centers of the star at \(0\) and \(d\hat{\boldsymbol x}\). Write \(I_1=I(\boldsymbol x)\), \(I_2=I(\boldsymbol x-d\hat{\boldsymbol x})\) and \(b_i=1-f_i=\int A I_i\,d^2x\). Pointwise \(A(I_2-I_1)\le(I_2-I_1)_+\), so
\[
b_2-b_1\le\int(I_2-I_1)_+\,d^2x
=\tfrac12\int |I_2-I_1|\,d^2x.
\]
Equality for a specified shift is achieved by setting \(A=1\) where \(I_2>I_1\) and \(A=0\) where \(I_2<I_1\). For a radially decreasing disk the sign switches on the perpendicular bisector \(x=d/2\), with ties where the intensities agree. If \(C(x)\) is the fraction of unocculted light with coordinate at most \(x\), the integral above is
\[
\int_{x>d/2}(I_2-I_1)\,d^2x
=C(d/2)-[1-C(d/2)]=2C(d/2)-1.
\]
This is the flux of a central strip of width \(d\). The maximizing edge sweeps that strip. Thus **the maximum drop at fixed displacement is known over all shapes**, including disconnected clumps, holes, curved edges, arbitrary gradients and semitransparent structure, provided the whole projected opacity map translates by a common displacement. With wavelength-dependent \(A_\lambda\), apply the same inequality at each wavelength and integrate with the band response. If the monochromatic stellar intensities are radially nonincreasing, their difference has the same sign at a given point, so the bound uses exactly the band-integrated stellar profile. It allows completely arbitrary chromatic extinction within that passband under this condition.

For a single plane, \(d\) and the stellar radius in the calculation must be expressed in the same plane. The numerical speeds take the screen to lie near the star. The bound applies to \(|\boldsymbol d|/\Delta t\), the magnitude of the interval-averaged vector velocity, and also bounds the mean speed along a curved path from below. It leaves the velocity at any one specified moment undetermined. A tilted straight edge requires a speed at least as large as the speed perpendicular to that edge.

### Minimum at the two measured levels

The maximizing edge for the difference alone has \(b_1\simeq0.416\) and \(b_2\simeq0.584\) at the G threshold. The data require \(b_1=0.223776\), \(b_2=0.391053\). To find the true minimum for both levels in a single effective band, fix \(d\) and \(b_1\). For any real multiplier \(\lambda\),
\[
 b_2 \le \lambda b_1+\int(I_2-\lambda I_1)_+\,d^2x .
\]
Choose \(\lambda\) so that the optimum mask, \(A=1\) where \(I_2>\lambda I_1\) and \(A=0\) where \(I_2<\lambda I_1\), has the measured \(b_1\). On ties a partial mask is allowed. This choice saturates the inequality and proves optimality. Equivalently one fills pixels in descending \(I_2/I_1\), starting with the region illuminated exclusively at the second epoch. At the G solution the optimal edge is curved. For the power-2 profile used here, \(\log I(x,y)\) is concave in \(x\) on each disk chord. The threshold mask therefore selects a right-hand interval in each row, which can be continued beyond the second disk. Translating farther raises or preserves its second loss, so the optimized second loss is nondecreasing in \(d\). I integrated this mask over disk chords and bisected in \(d\). Doubling the outer quadrature from 128 to 256 nodes changed the quoted speeds by less than \(0.001\) km/s. For comparison, the opaque straight edge at the measured levels requires \(d=C^{-1}(b_2)-C^{-1}(b_1)\).

I used \(I(r)/I(0)=1-g+g\mu^h\), with \(\mu=\sqrt{1-(r/R)^2}\). The Claret–Southworth ATLAS grid at 6000 K, interpolated from \(\log g=4.0\) and 4.5 at solar metallicity and microturbulence 2 km/s, gives \((g,h)=(0.74376,0.65791)\) in G, \((0.80359,0.72004)\) in BP and \((0.66429,0.54751)\) in RP. The integrated unit-radius brightness is \(\pi[1-g+2g/(h+2)]\) before normalization. I use the tabulated Gaia passbands as atmosphere proxies for DR4. [Claret and Southworth model and coefficients, Table 1](https://cdsarc.cds.unistra.fr/viz-bin/cat/J/A%2BA/664/A128)

| Band and intensity model | Difference-only floor \(d/R\), km/s | Both levels, arbitrary effective-band mask \(d/R\), km/s | Both levels, opaque straight edge \(d/R\), km/s |
|---|---:|---:|---:|
| G, power-2 | 0.24362, **13.01** | 0.25098, **13.40** | 0.25999, **13.89** |
| G, uniform | 0.26352, 14.07 | 0.26352, 14.07 | 0.27754, 14.82 |
| BP, power-2 | 0.26069, **13.92** | 0.26280, **14.04** | 0.26487, **14.15** |
| BP, uniform | 0.28602, 15.28 | 0.28602, 15.28 | 0.28956, 15.47 |

In the uniform case the overlap has \(I_2/I_1=1\) and there is enough of it to set the first loss without reducing the optimum difference. For G, the power-2 calculation gives \(d_{\min}=0.25098(812{,}958)=204{,}030\) km for both levels of one effective G mask. Limb darkening makes the difference-only bound 7.6% lower than for a uniform disk. Linear coefficients 0.4 to 0.75 as a stress test give G difference-only floors of 13.35 to 12.59 km/s. The radius uncertainty is about ±1.0 km/s on all the speeds. The purely formal G two-transit flux errors give about ±0.10 km/s on the difference-only floor.

The exact two-level calculation in each band uses a single mask within that band, as for opacity that is grey there or a separable stellar spectrum and limb profile within the band. With arbitrary nonseparable wavelength-dependent intensity and extinction, the two-level optimum uses the same threshold construction in \((x,y,\lambda)\) with a single multiplier for a single band. For G alone the exact chromatic optimum is bracketed by 13.01 and 13.40 km/s in this stellar model, since all such screens obey the lower value and the optimal grey G mask is an admissible special case for the two G measurements. If both bands are trustworthy and due to translation, the stronger fully chromatic lower bound is 13.92 km/s from BP. The independently optimized effective-band numbers do not prove attainability of a joint physical wavelength-dependent opacity law for the overlapping passbands. Such a joint minimum would require the wavelength-resolved intensity and response and the choice of admissible extinction laws. The G-only edge number is a reference model. The colours disfavor a single grey mask as a joint fit.

**I have high confidence in the inequality and numerical minima under their stated assumptions, and moderate confidence in applying a roughly 13–14 km/s near-star pattern-speed floor to this event. The interpretation of the two transits dominates the uncertainty.**

## 3. What can break the inference?

**Photometric calibration, windowing and source assignment.** Both rows contain nine G observations, with S/N 1249 and 548. The first and second acquisition flags are 8384 (\(0x20c0\)) and 8240 (\(0x2030\)). Under the published DPAC acquisition bit map the second has the AF truncated/trimmed indicator and the modifier for nominal, non-trimmed geometry. The first has the 2D AF window bit. The standard transit-ID packing gives different fields of view and CCD rows, (2, 1) and (1, 7). Both have transit processing 564 and XP info \((0,0)\). The 12-element PhotPipe arrays are \((0,128,128,128,128,128,128,128,128,128,7808,3584)\) and \((0,128,128,128,128,128,128,128,128,128,3712,3712)\). The repeated 128s occur at every event epoch with the corresponding G observations populated and nowhere in the pre-event sample. I found field definitions but no verified DR4 PhotPipe bit interpretation for those integers. The event configuration has no like-for-like pre-event comparison in this CSV. [Gaia DR4 epoch photometry schema](https://gaia.aip.de/metadata/gaiadr4/epoch_photometry/) · [DPAC acquisition flag decoding](https://esa.github.io/gaia-supdate/_modules/gaiasupdate/utils.html) · [Gaia transit-ID packing](https://gea.esac.esa.int/archive/documentation/GDR3/Gaia_archive/chap_datamodel/sec_dm_photometry/ssec_dm_epoch_photometry.html)

The pre-event G range is 0.019 mag and the median absolute deviation is 0.0053 mag. Some recovered G observations are 0.03–0.056 mag brighter than the pre-event median. Their cause is unspecified, and adopting even the brightest as the baseline would lower the fractional G step by only about 5%. A spurious step at constant true flux requires the second G measurement to be down 21.55% relative to the first, or the first to be up 27.47% relative to the second. Equivalently an additive differential error of \(0.1673F_0\) is needed. An error of \(0.02F_0\) in the direction that inflates the measured difference lowers the G bound to 11.45 km/s. Errors of \(0.05F_0\) or \(0.10F_0\) lower it to 9.11 or 5.22 km/s. In BP a full spurious step requires 26.4% loss relative to the first BP transit. Formal significances of about \(131\sigma\) and \(111\sigma\) cannot test a coherent flux loss across a field of view, changing window or gate, blend, calibration colour error, or mismatched detection. The coincident BP drop and independent ground-based fading make a real event strongly credible. The ground data do not verify the 4.2-hour slope. Per-CCD G fluxes, image windows, centroids, and nearby sources would bound the errors that matter here. The event rows provide no quantitative ceiling on those errors.

**BP and RP distinguish some effects but also have their own systematics.** \(BP-G\) reddens by 0.132 and 0.201 mag from its normal value, and \(BP-RP\) at the second epoch is 1.208 vs a normal 0.811. Relative to their individual baselines, the second transit loses 49.4% in BP, 39.1% in G and 27.1% in RP. For the adopted intensity profiles, the largest loss difference from one common grey mask at the same time is the total variation between the normalized profiles, 0.0131 for BP versus G and 0.0306 for BP versus RP. The observed loss differences are 0.089 and 0.103 in BP versus G, and 0.223 in BP versus RP at the second epoch. A grey translating screen near the inferred speed would change the G flux by at most about \(0.0004F_0\) over 30–37 s. Even the first BP–G discrepancy would require a near-star pattern speed of order \(3{,}000\) km/s if attributed to grey translation in those 29 s. Chromatic opacity, a changing mixture of stellar colours, or instrumental effects can produce the colours. Missing RP at the first epoch rules out a direct RP ingress slope. During the deep state all three bands are near 0.003 of baseline despite lower BP/RP S/N. This is compatible with nearly complete obscuration and leaves the nature of the faint residual uncertain.

**Stellar barycentric and binary motion.** A screen passing a star moving in its own binary orbit measures the projected vector difference \(\boldsymbol v_{\rm pattern}-\boldsymbol v_\star\) near the system. Both share the bulk motion if gravitationally associated. For a bound on the pattern's speed about the system barycenter from photometry alone, one would need an upper bound on the relevant stellar chord speed. The triangle inequality then gives at most a floor of \(\max(0,v_{\rm floor}-v_{\star,\max})\). Gaia's 51 km/s is a sampled peak-to-peak range after outlier removal, with seven transits and four processed with deblending according to the supplied counts. For a real circular single-lined RV curve of that star with negligible errors, it implies \(K_1\ge25.5\) km/s, with equality only for full coverage of extrema. Sparse and deblended measurements leave the variability, amplitude, phase, inclination and association with the TESS signal unconfirmed. [Gaia DR3 definitions of the robust RV amplitude and deblended transits](https://gea.esac.esa.int/archive/documentation/GDR3/Gaia_archive/chap_datamodel/sec_dm_main_source_catalogue/ssec_dm_gaia_source.html)

As a scale example, \(P=1.9\) d, \(K_1=25.5\) km/s and \(i=90^\circ\) imply \(a_1=K_1P/(2\pi)=6.66\times10^5\) km \(=0.82R_\star\). The largest projected chord over the Gaia interval is \(2a_1\sin(\pi\Delta t/P)=3.83\times10^5\) km, or 25.1 km/s averaged over the interval. The required G chord is only \(2.04\times10^5\) km. At favorable phase this star can supply the full change against a slowly moving or momentarily stationary pattern. For \(P=1.9\) d the illustrative mass function \(PK_1^3/(2\pi G)=0.00326\,M_\odot\) would take a companion of roughly \(0.18\,M_\odot\) for a \(1.1\,M_\odot\) primary viewed edge-on. That need not add appreciable G light. If the TESS signal were ellipsoidal at twice the orbital frequency, a 3.6–4.0 d binary would give a still larger stellar reflex radius at the same \(K_1\). An unchanged stationary screen sampled only by a strictly repeating 1.9 d stellar orbit would repeat its flux and cannot by itself account for the sustained deep state plus ingress. Slower secular drift or changes in the pattern can take the whole binary excursion into the shadow.

**Several stellar disks or variable background light.** A constant uneclipsed contribution \(c\) to the normal G light increases the variable star's fractional loss difference to \(0.16728/(1-c)\). The faintest G epochs are \(0.00327\)–\(0.00335\) of baseline, so \(c\lesssim0.0033\) if the same contribution is in the Gaia flux at all epochs. This changes the correction by at most 0.34%, and the single-star luminosity radius by about 0.17% if the temperatures and distance are unchanged. A second source that is itself obscured later is allowed to be much brighter. It can account for the whole step if it provides at least 16.7% of baseline G and loses corresponding flux. Its own radius, colour and motion then matter. For two equally bright stars of the inferred temperature at the same distance, each radius would be \(1.17/\sqrt{2}=0.83R_\odot\). A static composite source undergoing a common translation still obeys the general intensity-overlap inequality with its true two-dimensional brightness distribution. The one-disk numeric result cannot be transferred to independently moving stars, variable contaminating light, or different Gaia and ground apertures without a source model.

**Intrinsic variability and a structured stellar surface.** If the 1.5% TESS signal were a sinusoidal semiamplitude at 1.8–2.0 d, its largest change over 4.228 h would be \(2(0.015)\sin(\pi\Delta t/P)=0.82\)–0.91% of baseline in TESS, and half that if 1.5% refers to peak-to-peak. This is far smaller than the ingress step if the amplitude is similar in G and at the event epoch. A rotation interpretation gives \(v_{\rm eq}=2\pi R/P\simeq30\)–33 km/s. Axisymmetric limb darkening is invariant under stellar rotation, while spots or bright features move across the pattern. A compact luminous feature carrying \(\sim17\%\) of baseline G could disappear from view over a much smaller displacement than the disk bound. A changing source flux of \(0.167 F_0\), for instance decay of a flare superposed on an already dimmed star or a separate stellar eclipse, could also supply the full difference. The normal-epoch scatter and the supplied TESS signal give no evidence for changes this large. They do not provide a contemporaneous limit on every transient or on the small-scale surface contrast. A purely intrinsic mechanism also has to explain the sustained \(\sim99.67\%\) G suppression at the deep epochs.

**Pattern evolution and the relation to material.** An absorbing screen can cover the whole star, sit still, and change its uniform effective optical depth from \(-\ln(0.7762)=0.253\) to \(-\ln(0.6089)=0.496\) in G. A change of 0.243 over 4.228 h, or \(1.59\times10^{-5}\ {\rm s^{-1}}\), reproduces the full G step at zero translation. The BP step requires 0.306 in BP and the deep G flux requires about 5.71 if interpreted as uniform attenuation. A changing dust column, opacity or covering fraction, a rotating or tilting screen, differential-motion clumps, expansion, a moving shadow, or replenishment can all break the common, time-invariant translation assumption. For example, a feature at a lever arm of 0.1 AU moves at 13 km/s under rotation with a period of about 84 d even with a fixed center. An advected pattern gives a projected relative velocity of that pattern. Identifying it with the orbital speed of a parent body requires a separate dynamical argument. Light scattered or emitted into the beam with time-dependent strength, refraction, lensing, diffraction, or changing instrumental background can also violate the passive \(0\le A\le1\) multiplicative model. An extra varying contribution of \(0.167F_0\) would suffice for G. Pure positive gravitational magnification of a steady star at baseline cannot explain the faint floor. Geometrical extinction is natural for a near-star screen on these scales. For a sufficiently nearby small screen, its projected stellar image can be smaller than the optical Fresnel scale and geometric extinction needs reassessment.

**Screen distance, observer motion and finite exposure.** Let \(s=D_{\rm screen}/D_\star\). In the small-angle approximation the star footprint has radius \(sR_\star\) and its transverse velocity at the screen is \(s\boldsymbol v_\star+(1-s)\boldsymbol v_{\rm obs}\). The strict G floor in the screen plane is then \(13.0s\) km/s **relative to that footprint**. At half distance this is 6.5 km/s and the observer's annual velocity can contribute up to about 15 km/s there. At \(s\simeq1\) that contribution essentially cancels. A separation of 5 AU in this 426 pc system gives \(1-s\simeq6\times10^{-8}\). A foreground interpretation also has to account for ground and Gaia sightlines that can be separated by up to order \(10^6(1-s)\) km at the screen, even if the light curves are sampled at different times. Bulk stellar motion, if the screen is unrelated, scales as \(4.7405d_{\rm kpc}=2.02\) km/s per mas/yr, so even 6.5 mas/yr would be comparable to the nominal near-star floor. No proper motion or screen distance is given. The Gaia effective G exposure spans order 44 s across CCDs. A pair of sample times within the two transits must have a flux difference at least as large as their mean difference if the means are unbiased. Allowing an extra 44 s in their separation lowers the inferred mean-speed floor by about 0.3%. In contrast, changing the field-of-view photometric response between exposures can change the actual measured flux by an unknown amount. [Gaia G transit timing convention](https://gea.esac.esa.int/archive/documentation/GDR3/Gaia_archive/chap_datamodel/sec_dm_photometry/ssec_dm_epoch_photometry.html)

**I have high confidence that binary reflex, observer geometry and changing opacity can invalidate a body-speed interpretation. I have low confidence that the available RV, TESS and Gaia quality information identifies or rules out those explanations for this star. Confidence in genuine large-scale fading is much higher than confidence in a particular interpretation of the hour-scale slope.**

## 4. Extent and a circular orbit

**Instantaneous coverage.** The three deep G epochs retain 0.00335, 0.00327 and 0.00330 of baseline. Under passive extinction of the one stellar disk, an optically thick circular patch centered on the star uses the minimum possible area because it covers the brightest region first. For the adopted G intensity, blocking 0.9967 needs 99.27% of the disk area even in this optimal patch. The projection of opacity support onto any axis must enclose a strip carrying at least 0.9967 of the light. A centered strip has maximum flux for its width, so the minimum width is \(2C^{-1}[(1+0.9967)/2]=1.942R\), or \(0.0106\) AU at the star. These are shadow coverage bounds at an epoch, scaled by \(s\) for a foreground screen. The opaque solid core could be much smaller if the absorbing material extends beyond it.

**Length if the same shadow moves steadily.** Suppose the same approximately straight translation at speed \(v\) applies during the 72 d from MJD 57839 to 57911, and the ground-band deep flux can be approximated by the G disk profile. In the screen frame, stellar centers separated by \(L=vT\) must both lose at least 94% of their flux. If the opacity support projects onto the motion axis from \(x_{\min}\) to \(x_{\max}\), each deep epoch requires \(x_{\max}\ge x_{\rm center}+C^{-1}(0.94)\) and \(x_{\min}\le x_{\rm center}-C^{-1}(0.94)\). This follows by placing an opaque half-plane at either limit, which maximizes the supported loss on that side. Consequently
\[
W_\parallel\ \ge\ L+2C^{-1}(0.94)
                 =vT+1.488R_\star .
\]
Using the G difference-only floor as a continuing speed gives \(L=0.541\) AU and \(W_\parallel\ge0.549\) AU. Using the two-level G mask minimum gives \(0.565\) AU for the extent. If BP supplies the floor and the same pattern and speed apply, the estimate is about \(0.587\) AU using the G profile for the deep ground-band correction. The stellar-diameter term is small for this particular extrapolation. These are extents of obscuring material along the track, and allow disjoint material within that extent. The supported width can be much greater. With general motion the same two-epoch width argument uses the net projected separation of the relevant footprints. The single fast ingress interval does not bound that separation across the later 72 d. Acceleration, reversals, stellar reflex, evolution and gaps in the ground time series all affect the duration inference. If the ground statement covers only sampled epochs, the width result still uses the two endpoints under the translating-mask assumptions, while statements about uninterrupted coverage or period require continuous depth through the interval.

**Ingress profile sanity check.** Approximating the ground band as G, the same sharp opaque edge and uniform speed would go from 10% to 92% loss over \(1.345R_\star\). The ground interval of 6.06 d alone would then give 2.09 km/s. The edge speed from Gaia predicts only 0.156 d from 10% to the first Gaia loss and only 0.579 d from the second Gaia loss to 92%. The actual interleaved gaps are 1.518 d and 4.366 d. Differences between ground and Gaia passbands limit a direct fit. Taken at face value these numbers call for a change in slope, such as structured opacity with a sharper feature embedded within a broader ingress, or a change in relative speed. A single constant-speed, straight, opaque edge is a poor description of the full ingress in one common band.

**Circular test-particle interpretation.** Suppose the star is effectively stationary in the system frame, the opacity follows a body of negligible mass on a circular orbit around \(1.1\,M_\odot\), and the projected speed floor is from that orbit. The total orbital speed is \(v_{\rm circ}=\sqrt{GM/a}\ge v_\perp\). With \(GM=1.460\times10^{11}\ {\rm km^3\,s^{-2}}\), the conservative G difference-only floor gives
\[
a\le\frac{GM}{(13.01~{\rm km\,s^{-1}})^2}
  =8.62\times10^8~{\rm km}=5.76~{\rm AU},\qquad
P\le\frac{2\pi GM}{(13.01~{\rm km\,s^{-1}})^3}
  =4{,}819~{\rm d}=13.2~{\rm yr}.
\]
Using the exact G mask value under its model gives 5.43 AU and 12.1 yr. Using the BP difference-only floor gives 5.03 AU and 10.8 yr. They are upper limits, scaling as \(M/v_{\rm floor}^2\) and \(M/v_{\rm floor}^3\), respectively. The adopted radius budget alone makes those limits uncertain at order 15% and 22%. At the upper limits 72 days is a small orbital phase change. At much shorter periods a constant projected speed through the entire event is an additional assumption. An eccentric bound orbit would instead imply \(r<2GM/v_\perp^2\) at an epoch with \(v_\perp\) at least the floor, from negative orbital energy. An almost parabolic orbit can have a very large \(a\) and \(P\) for the same local speed. If stellar reflex or opacity evolution supplies the slope, neither circular upper limit follows for the body.

There is a complementary **conditional lower period limit** for a single exactly repeating occultation light curve. If the \(>94\%\) ground-band state was uninterrupted for 72 d, \(P\le72\) d would place every phase in the deep state, conflicting with the 10% loss at MJD 57831.35. Also, for \(72<P\le79.65\) d that earlier shallow epoch plus one period falls inside the deep interval. Under those assumptions \(P>79.65\) d, corresponding to \(a>0.374\) AU at \(1.1\,M_\odot\). A 1.8–2.0 d period for an unchanged repeating occulting pattern is therefore incompatible with the continuous deep state. The TESS period could correspond to different physics. This argument supplies no period constraint for an evolving or nonrepeating obscurer. The five Gaia event measurements alone do not establish a recurrence period.

**I have high confidence in the geometry and Kepler scalings, moderate confidence in the instantaneous near-stellar coverage estimate conditional on true obscuration, and low confidence in applying a \(\sim0.55\) AU extent or a years-scale orbital upper limit to this specific body. Those interpretations require persistent advection and, for the orbital limit, an orbital origin for the relative motion.**

## Reproducibility

I retrieved the model rows with the following commands. Both stream to standard output.

```sh
curl -fsSL 'https://vizier.cfa.harvard.edu/viz-bin/asu-tsv?-source=J/A%2bA/664/A128/table1&Teff=6000&logg=4.0,4.5&Z=0&Vel=2&-out.all'

curl -fsSL 'https://raw.githubusercontent.com/casaluca/bolometric-corrections/master/grid.tar.gz' |
  tar xOzf - grid/STcolors_2MASS_GaiaDR2_EDR3_Rv3.1_EBV_0.00.dat |
  awk '($1==5750 || $1==6000 || $1==6250) && ($2==0 || $2==-0.5 || $2==0.5) && ($4==4 || $4==4.5) {print $1,$2,$3,$4,$6-$10}'
```

This Python 3 script reproduces the photometry, fits and arithmetic using the standard library. Run it from the workspace root.

```python
import csv
from collections import Counter
from math import asin, cos, log, log10, pi, sin, sqrt
from statistics import median

PATH = "docs/papers/rnaas_os0014/data/gaia_dr4_epoch_photometry.csv"
R_SUN, AU, DAY, GM_SUN = 695700.0, 149597870.7, 86400.0, 1.3271244e11
BANDS = ("g", "bp", "rp")
with open(PATH, newline="") as stream:
    rows = list(csv.DictReader(stream))
for row in rows:
    row["mjd"] = float(row["g_obs_time"]) + 55197.0
pre = [row for row in rows if row["mjd"] < 57800]
baseline = {b: median(float(r[b+"_mag"]) for r in pre if r[b+"_mag"])
            for b in BANDS}
base_flux = {b: median(float(r[b+"_flux"]) for r in pre if r[b+"_flux"])
             for b in BANDS}
ingress = [row for row in rows if 57832 < row["mjd"] < 57834]
dt = (ingress[1]["mjd"] - ingress[0]["mjd"]) * DAY

def frac(row, b):
    return 10**(-0.4 * (float(row[b+"_mag"]) - baseline[b]))

print("rows, baseline rows, mag, flux, seconds:", len(rows), len(pre),
      baseline, base_flux, dt)
for b in BANDS:
    mags = [float(r[b+"_mag"]) for r in pre if r[b+"_mag"]]
    print(b, "baseline range/MAD:", min(mags), max(mags),
          median(abs(m-baseline[b]) for m in mags))
for r in rows:
    if 57800 <= r["mjd"] < 57950:
        print(r["mjd"], r["transit_id"], r["g_n_obs"], [
            (b, float(r[b+"_mag"]), frac(r, b), float(r[b+"_flux_over_error"]),
             (float(r[b+"_obs_time"])-float(r["g_obs_time"]))*DAY)
            for b in BANDS if r[b+"_mag"]])
        print([(k, r[k]) for k in ("transit_acq_flags", "transit_proc_flags",
               "phot_ccd_proc_flags", "xp_ccd_info_flags")])
for k in ("transit_acq_flags", "transit_proc_flags", "phot_ccd_proc_flags",
          "xp_ccd_info_flags"):
    print(k, Counter(r[k] for r in pre), Counter(r[k] for r in rows))
print("Neighboring G epochs:", [(r["mjd"],r["g_mag"]) for r in rows
                               if 57750 <= r["mjd"] <= 58050])

dist = 1000/2.347
dm = 5*log10(dist/10)
abs_g = 12.455 - dm - 0.17
# Raw MARCS G3 correction. Use a differential correction on the Gaia solar zero.
def mix(a, b, weight):
    return a+(b-a)*weight

def interpolated_bc(temp, gravity, t0, t1, a0, a1, b0, b1):
    u, v = (temp-t0)/(t1-t0), (gravity-4.0)/0.5
    return mix(mix(a0,a1,u),mix(b0,b1,u),v)

bc_star = interpolated_bc(6007,4.28,6000,6250,0.1025,0.1082,0.1004,0.1041)
bc_sun = interpolated_bc(5772,4.438,5750,6000,0.0902,0.1025,0.0895,0.1004)
bc = 0.08+bc_star-bc_sun
print("raw MARCS BC star and Sun:", bc_star,bc_sun)
lum = 10**(0.4*(4.74-abs_g-bc))
rad = sqrt(lum)*(5772/6007)**2
R = R_SUN*rad
print("distance, modulus, abs G, BC_G, L, R/Rsun, R:",
      dist, dm, abs_g, bc, lum, rad, R)
print("gravity radius:", sqrt(1.1*274.2/10**(4.28-2)))
print("fractional radius budget:",
      sqrt((0.04/2.347)**2+(2*150/6007)**2+
           (0.2*log(10))**2*(0.10**2+0.04**2+0.02**2)))

def root(fn, target, lo, hi, steps=32):
    for _ in range(steps):
        mid = (lo + hi)/2
        if fn(mid) < target:
            lo = mid
        else:
            hi = mid
    return (lo + hi)/2

def gauss(n):
    """Gauss–Legendre nodes and weights on [-1, 1]."""
    pairs = []
    for j in range(1, n//2+1):
        x = cos(pi*(j-0.25)/(n+0.5))
        for _ in range(20):
            a, b = 0., 1.
            for k in range(1, n+1):
                a, b = b, ((2*k-1)*x*b-(k-1)*a)/k
            derivative = n*(a-x*b)/(1-x*x)
            step = b/derivative
            if abs(step) < 1e-15:
                break
            x -= step
        weight = 2/((1-x*x)*derivative**2)
        pairs.extend([(-x,weight), (x,weight)])
    return pairs

GX = gauss(24)
GY = gauss(128)
G256 = gauss(256)
LD = {"g": (0.743756, 0.657912), "bp": (0.803588, 0.72004),
      "rp": (0.664292, 0.547512)}

def integral(fn, a, b, grid):
    mid, half = (a+b)/2, (b-a)/2
    return half*sum(w*fn(mid+half*x) for x,w in grid)

def norm(g, h):
    return pi*(1-g+2*g/(h+2))

def cdf(x, g, h):
    def chord(theta):
        q = cos(theta)
        # x = sin(theta); y = q sin(phi) in each chord
        return 2*((1-g)*q*q+g*q**(2+h)*
                  integral(lambda phi: cos(phi)**(h+1), 0, pi/2, GX))
    return 0.5 + integral(chord, 0, asin(x), GX)/norm(g,h)

def optimal_losses(d, ratio_limit, g, h, grid):
    """Losses for the mask 1{I(second) > ratio_limit * I(first)}."""
    def intensity(x, q):
        return 1-g+g*max(0, q*q-x*x)**(h/2)

    def slice_tail(start, q):
        if start >= q:
            return 0.
        angle = asin(max(-1, start/q))
        return ((1-g)*(q-start)+g*q**(1+h)*
                integral(lambda theta: cos(theta)**(1+h), angle, pi/2, GX))

    losses1, losses2 = 0., 0.
    # Separate the outer y range where the two circular slices are disjoint.
    split = asin(sqrt(1-(d/2)**2))
    for left, right in ((0., split), (split, pi/2)):
        mid, half = (left+right)/2, (right-left)/2
        for x,w in grid:
            q = cos(mid+half*x)
            if 2*q <= d:
                cut = d-q
            else:
                lo, hi = d-q, q
                cut = root(lambda x: intensity(x-d,q)/intensity(x,q),
                           ratio_limit, lo, hi, 28)
            weight = 2*q*w*half
            losses1 += weight*slice_tail(cut,q)
            losses2 += weight*slice_tail(cut-d,q)
    return losses1/norm(g,h), losses2/norm(g,h)

def exact_for_losses(b1, b2, g, h, grid):
    def max_b2(d):
        best_change_b1, best_change_b2 = optimal_losses(d, 1, g, h, grid)
        if b1 >= best_change_b1:
            # Only the below-1 multiplier branch needs a separate solver.
            raise ValueError("This solver assumes the above-1 multiplier branch")
        lim = root(lambda k: -optimal_losses(d,k,g,h,grid)[0],
                   -b1, 1, 1/(1-g), 22)
        return optimal_losses(d,lim,g,h,grid)[1]
    # For the two supplied pairs, the root lies between the TV and edge values.
    tv = 2*root(lambda x: cdf(x,g,h), (1+b2-b1)/2, 0, 1)
    edge = (root(lambda x: cdf(x,g,h), b2, -1, 1) -
            root(lambda x: cdf(x,g,h), b1, -1, 1))
    return root(max_b2, b2, tv-0.0001, edge+0.0001, 22)

def compare(b1,b2,g,h):
    tv = 2*root(lambda x: cdf(x,g,h), (1+b2-b1)/2, 0, 1)
    edge = (root(lambda x: cdf(x,g,h), b2, -1, 1) -
            root(lambda x: cdf(x,g,h), b1, -1, 1))
    return tv,edge

def vprint(ds):
    return [(round(d,7),round(d*R/dt,5)) for d in ds]

def limits(v):
    a = 1.1*GM_SUN/v**2
    return a/AU, 2*pi*a/v/DAY

for b in ("g","bp"):
    f1,f2 = (frac(row,b) for row in ingress)
    b1,b2 = 1-f1,1-f2
    direct1,direct2 = (float(row[b+"_flux"])/base_flux[b] for row in ingress)
    err = sqrt(sum((frac(r,b)/float(r[b+"_flux_over_error"]))**2 for r in ingress))
    print(b, "losses, difference, direct difference, random error:",
          b1,b2,b2-b1,direct1-direct2,err)
    g,h = LD[b]
    tv,edge = compare(b1,b2,g,h)
    exact = exact_for_losses(b1,b2,g,h,GY)
    refined = exact_for_losses(b1,b2,g,h,G256)
    print(b, "TV, exact, refined, sharp edge, uniform TV/edge (Rstar,km/s):",
          vprint([tv,exact,refined,edge,*compare(b1,b2,0,1)]))
    print("V at local slope only:", (b2-b1)/dt*R/
          ((2*(1-g)+2*g*integral(lambda x: cos(x)**(1+h),0,pi/2,GX))/norm(g,h)))
    print("conditional a (AU) and P (d) at TV, exact, edge:",
          [limits(d*R/dt) for d in (tv,refined,edge)])
    print("72 d extent L, L+2x94 (AU), x94/R:",
          [(d*R/dt*72*DAY/AU,
            (d*R/dt*72*DAY+2*R*root(lambda x: cdf(x,g,h),0.94,0,1))/AU)
           for d in (tv,refined,edge)],root(lambda x:cdf(x,g,h),0.94,0,1))

def radial_tv(first,second):
    g1,h1 = LD[first]
    g2,h2 = LD[second]
    def diff(mu):
        return ((1-g1+g1*mu**h1)/norm(g1,h1) -
                (1-g2+g2*mu**h2)/norm(g2,h2))
    return pi*integral(lambda mu: mu*abs(diff(mu)),0,1,G256)

print("grey max colour differences:",[(a,b,radial_tv(a,b))
      for a,b in (("bp","g"),("g","rp"),("bp","rp"))])
g,h = LD["g"]
f1,f2 = (frac(row,"g") for row in ingress)
print("G step sensitivity to lowering real observed flux difference:",
      [(a, vprint([compare(1-f1,1-f2-a,g,h)[0]])[0])
       for a in (0.,0.01,0.02,0.05,0.10,0.15)])
print("RV/rotation scenarios, including twice the photometric period:")
for p in (1.8,1.9,2,3.8,4):
    per = p*DAY
    amp = 25.5
    print(p, 2*pi*R/per, amp*per/(2*pi)/R,
          2*(amp*per/(2*pi))*sin(pi*dt/per)/dt,
          (1.1*GM_SUN*(per/(2*pi))**2)**(1/3)/AU,
          per*amp**3/(2*pi*GM_SUN))
print("72 day orbital requirement (AU, km/s):",
      (1.1*GM_SUN*(72*DAY/(2*pi))**2)**(1/3)/AU,
      (2*pi*1.1*GM_SUN/(72*DAY))**(1/3))
print("deep G fluxes:", [frac(r,"g") for r in rows if 57860<r["mjd"]<57890])

for row in ingress:
    tid = int(row["transit_id"])
    print("FoV and row, and acquisition flag in hex:",
          1+((tid>>15)&3),(tid>>12)&7,hex(int(row["transit_acq_flags"])))
print("first recovery epoch:", next((r["mjd"],r["g_mag"]) for r in rows
                                  if r["mjd"] > 57890))
print("G depth step in optical depth:", log(f1/f2))
print("BP depth step in optical depth:",
      log(frac(ingress[0],"bp")/frac(ingress[1],"bp")))
print("linear-limb-law stress test (coefficient, G TV and edge):",
      [(u,vprint(compare(1-f1,1-f2,u,1))) for u in (.4,.55,.75)])
_, edge = compare(1-f1,1-f2,g,h)
v_edge = edge*R/dt
x10,x1,x2,x92 = (root(lambda x: cdf(x,g,h), p, -1, 1)
                  for p in (.10,1-f1,1-f2,.92))
print("opaque edge with ground fractions: x/R, G-matching offsets (days), "
      "and ground 10-to-92 speed:",
      [x10,x1,x2,x92], (x1-x10)*R/v_edge/DAY, (x92-x2)*R/v_edge/DAY,
      (x92-x10)*R/((57837.41-57831.35)*DAY))
pmin = (57911-57831.35)*DAY
print("same recurrent ground-band shape: min period and a",
      pmin/DAY,(1.1*GM_SUN*(pmin/(2*pi))**2)**(1/3)/AU)
print("angular radius microarcsec:", R/AU*2.347*1000)

def enclosed(r,g,h):
    return pi*((1-g)*r*r+2*g/(h+2)*
               (1-(1-r*r)**(1+h/2)))/norm(g,h)

b = 0.9967
r_patch = root(lambda r: enclosed(r,g,h),b,0,1)
w_strip = 2*root(lambda x: cdf(x,g,h),(1+b)/2,0,1)
print("single deep-epoch radius/area fraction of opaque central patch, "
      "minimum width in any direction (Rstar), deep optical depth:",
      r_patch, r_patch**2, w_strip, -log(1-b))
for p in (1.8, 2.0):
    print("TESS sinusoid max step (P, fraction):", p, 2*.015*sin(pi*dt/(p*DAY)))
```
