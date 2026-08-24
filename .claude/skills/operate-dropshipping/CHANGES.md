# Changes to the operate-dropshipping skill

Applied against the original package. Each defect below was reproduced before
the fix and is now covered by a regression test.

## Fixed defects

**Zero-purchase campaigns could never be killed.** `estimated_break_even_cac`
defaulted to `0`, and the kill branch was gated behind `decision_be_cac > 0`. A
campaign that had spent any amount with no sales returned `INSUFFICIENT_DATA`
and the advice "gather more data", indefinitely. A payload with zero purchases
now must carry `estimated_break_even_cac` or `max_test_loss`, and `max_test_loss`
acts as an absolute backstop that overrides every other verdict.

**The economics term carried no information.** `(multiple - 1) / 2 * 15`
saturated at exactly `multiple == 3`, which is also the hard-fail floor, so
every surviving product scored an identical 15/15 — a 3x product tied a 10x
product at 88.0. Rescaled to award no credit at 2x and full credit at 6x.

**Ad longevity was monotonically good, so saturation was invisible.** A product
advertised for 400 days by 40 sellers scored the same as one at 30 days with 3
sellers. Added `competitor_count` and a saturation index driven by seller count
and amplified by duration, so a long-running product with few sellers is still
rewarded as a durable winner while a crowded one is penalised or killed.

**Scaling fired at three purchases.** `purchases >= 3` was enough to return
`SCALE_CONTROLLED`, where the CAC confidence interval spans roughly ±60%.
Scaling now requires the pessimistic end of a 95% Poisson interval on purchase
count to clear break-even, which the point estimate alone cannot satisfy at low
n. `--min-purchases`, `--kill-multiple`, `--min-days` and `--cac-safety-margin`
replace the previously hardcoded thresholds.

**Learning-phase data was indistinguishable from settled data.** Added
`days_running`; qualifying economics inside the learning window return
`HOLD_LEARNING_PHASE` rather than a scale instruction.

**Currency and attribution were unrecorded** despite
`references/automation-and-human-gates.md` warning about both. Added `currency`
and `revenue_source`; platform-reported revenue now raises an attribution
warning, and spend approaching the loss cap warns before it is breached.

## Added

**`scripts/gate_check.py` and `assets/control-ledger-template.json`.** Gate
transitions were previously honour-system: nothing prevented a gate being
declared complete. The ledger is now machine-checkable state, and `gate_check.py`
derives the current gate from recorded evidence, listing blockers per gate.
`--advance-to N` exits non-zero when an earlier gate is incomplete. It also
cross-checks gates — an approved maximum downside that exceeds available test
cash or breaches the protected reserve floor blocks Gate 3.

**`tests/` and `evals/`.** 69 unit tests covering boundaries (markup at exactly
3x, shipping at the ceiling, ad days at 14, zero-denominator paths, input
validation) and regressions for each defect above, plus 15 end-to-end scenarios
asserting the verdict a competent operator should reach. Run both with
`python3 run_checks.py`. Stdlib only, no dependencies.

## Behaviour changes worth knowing

- A bare-minimum 3x-markup product now scores ~72 and returns `VALIDATE_MORE`
  rather than clearing as a launch candidate.
- Omitting `competitor_count` leaves saturation unscored and adds a missing-proof
  entry, which caps the verdict below `LAUNCH_CANDIDATE`.
- A passing product with no `evidence_url` blocks Gate 1 in `gate_check.py`.

## Not addressed

Deliberately out of scope for this pass, in rough priority order: no
portfolio-level stop rule (the Gate 1-to-8 loop still has no "you have killed
three products and spent 70% of test cash, stop and reassess" condition); no
anchored rubric defining what a 4/5 rating means, so more than half the product
score remains unanchored judgement; `diagnoses` still returns every threshold
crossed rather than naming the earliest failing funnel stage; no base-rate
framing that most product tests lose money; no blended-ROAS/MER check against
platform attribution; no chargeback-rate thresholds or EU/UK GPSR, EPR, VAT and
sales-tax nexus coverage; and `SKILL.md` still carries all nine gates inline.
