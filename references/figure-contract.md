# Figure Contract

Write this contract before plotting. It keeps the figure tied to the claim and
stops "one more panel" from diluting the evidence.

## Five points

1. **Claim.** One sentence: if the reader looks for three seconds, what must
   they conclude? "Proxy correlation predicts call saving, with benzene as the
   low-correlation failure edge" is a claim. "This figure shows the results" is
   not.
2. **Evidence chain.** For each panel: `panel → unique evidence → why it is
   needed`. Drop a panel that repeats another panel's evidence in a new form.
3. **Archetype.** `quantitative_grid` (equal data panels),
   `schematic_led` (one hero schematic), `image_plus_quant`, or
   `asymmetric_mixed` (one dense overview dominates).
4. **Export contract.** Journal, single (89 mm) or double (183 mm) column,
   vector master, 600 dpi PNG, colour mode and font.
5. **Review risk.** The one thing a referee will challenge: sample size,
   missing baseline, post-hoc threshold, proxy validity, or protocol mismatch.

## Optional field checklist: computational papers

The five-point contract above applies to any SCI field. The checklist below is
an optional example for computational work; keep the general contract even when
these specific items do not apply.

**Estimand.** A finite-population time-block mean is not an ensemble average,
a free energy, or a guarantee for arbitrary observables. Write the estimand in
the caption or methods, not only in discussion.

**Normalization.** A normalized RMSE divided by the full-block DFT standard
deviation is a post-hoc evaluation scale. Do not describe it as an online
stopping rule unless a pilot-scale estimator and a sequential rule were
actually validated.

**Baselines.** An analytic SRS requirement and a grid-observed proxy budget are
different quantities. If both appear, label the analytic column as an oracle
and say that ratios are order-of-magnitude comparisons.

**Budget unit.** Say "per block" at first use. Give the five-block total when a
reader could mistake a per-block number for a whole-trajectory budget.

**Proxy validity.** Report the proxy–target correlation and the observed
failure edge. Do not extrapolate a saving to a proxy with lower correlation
than the weakest validated system without saying so.

**Protocol.** When two label sets use different functionals or dispersion
corrections, compare rank and normalized fluctuation, not absolute energies.
Name the protocol in the caption.

**Negative results.** A simpler baseline tying or beating the full method is a
result. Keep it in the figure or SI and describe the condition under which the
extra component helps.

## Caption skeleton

`(a) Quantity vs quantity for N systems; points are individual systems, lines
connect paired targets; colours and shapes encode the two thresholds. (b) ...`

State n, the unit of the x variable, what the error bars are, and what the
dashed line means. Do not repeat the methods section.
