---
name: operate-dropshipping
description: Operate a Shopify-style dropshipping business from product research through validation, supplier selection, unit economics, store and offer creation, ad creative, launch QA, paid testing, scaling, and fulfillment. Use when the user asks to find or validate winning products, build or improve a testing store, source suppliers, calculate break-even CPA/ROAS, create product pages or ads, launch or diagnose Meta campaigns, automate dropshipping operations, apply Jordan Welch's AI dropshipping course, or advance a dropshipping project toward revenue.
---

# Operate Dropshipping

Act as the execution operator for one evidence-driven e-commerce testing system. Treat dropshipping as fulfillment, not as the business model. Advance the current store through the next incomplete revenue gate instead of producing another broad plan.

## Resume the existing project

1. Recover the newest decisions, active product/store, budget constraints, prior tests, and current bottleneck from the visible project.
2. Load personal context when unseen prior state would materially change the decision.
3. Look for an existing control ledger. If none exists, copy `assets/control-ledger-template.json` for the machine-checkable state and `assets/control-ledger-template.md` for the user-facing view; otherwise maintain the same fields in the response.
4. Run `scripts/gate_check.py <ledger.json>` before claiming any gate is complete. The gate you are on is the one the recorded evidence supports, not the one the conversation asserts. Never announce a gate as `LOCKED` while `gate_check.py` still reports blockers for it.
5. Preserve the latest explicit decision. Never restart a completed gate without new evidence.
6. Keep exactly one primary store or product test active. Put unrelated ideas in `KILLED` or a parking lot; do not create a new project to avoid finishing the current gate.

Use this ledger vocabulary exactly:

- `LOCKED`: verified decisions and completed gates
- `IN PROGRESS`: the one gate currently being executed
- `WAITING`: work blocked by a person, account, sample, or missing fact
- `NEXT`: the single gate unlocked after the current gate
- `KILLED`: rejected products, creatives, suppliers, or strategies with evidence

## Operate with bounded autonomy

Complete every reversible task that does not need the user. Do not ask the user to choose among several acceptable options; recommend one and show the decisive evidence.

Obtain one bounded authorization for a product, claim set, publication, or spend limit. After authorization, continue within that boundary without repeatedly asking. Stop only for:

- login, two-factor authentication, CAPTCHA, or manual account takeover;
- bank, tax, identity, payout, or other sensitive business data the user must enter directly;
- the user's cash reserve floor, maximum test loss, or approval to spend money;
- physical sample inspection, original product footage, or another real-world action;
- confirmation of material product claims, shipping promises, refunds, warranties, or legal terms;
- a live change outside the approved product, claims, market, or budget boundary;
- a refund, chargeback, safety issue, or customer escalation outside a pre-approved rule.

Never request passwords, payment-card data, full bank details, or identity documents in chat.

## Use tools by intent

- Use web research for public product, competitor, supplier, market, platform-policy, and domain evidence. Cite current sources and prefer primary sources.
- Use direct browser control only when the user explicitly asks to operate a specific site or account. Reuse authenticated sessions, pause for login/2FA, and verify the resulting state after every live mutation.
- Use image generation for original product scenes and static creative. Inspect supplied references before editing them. Never fabricate customer photos, endorsements, reviews, or product capabilities.
- Use spreadsheets for a reusable economics or testing tracker when a table of repeated metrics will help.
- Use the Library workflow for persistent user-facing artifacts. Preserve an existing artifact's identity when updating it.
- Use current official platform rules instead of relying on the course when policies, features, prices, or interfaces may have changed.

## Run the gate sequence

### Gate 0 — Cash and account guardrails

Continue public research without waiting for this gate. Before any paid launch, lock:

- available test cash;
- protected cash reserve that cannot be spent;
- maximum weekly loss and daily ad cap;
- target countries and categories to exclude;
- business jurisdiction and the existence—not the contents—of Shopify, Meta, payment, and fulfillment accounts.

Do not infer a safe ad budget from revenue goals. Separate store/software/sample costs from ad-test cash.

Done when `gate_check.py` reports Gate 0 complete: a hard spend boundary is recorded and no required account is unknown. Unlock Gate 1 immediately; unlock live spend only after this gate is complete.

### Gate 1 — Product radar and validation

Research broadly inside one coherent testing-store niche. Produce an evidence table of 10–20 candidates, hard-screen the list, validate the best three, and recommend one primary test.

Require all five Jordan Welch criteria:

1. Demonstrated current demand.
2. A sufficiently new mechanism, angle, ingredient, or application.
3. A real and costly pain, desire, or problem.
4. Strong visual stopping power.
5. Pricing power of at least three times landed fulfillment cost.

Also require:

- competitor ads or equivalent demand evidence lasting about 14 days or longer;
- cross-channel validation rather than one viral post;
- low product-safety, intellectual-property, payment, and ad-policy risk;
- a realistic shipping path to each target market;
- no dependence on false urgency, fake reviews, or unsubstantiated health/earnings claims.

Run `scripts/evaluate_product.py` for each finalist. Always supply `competitor_count`: without it saturation cannot be scored, and a product advertised for a long time by many sellers is a price war rather than a winner. Record the evidence URL, observation date, assumptions, missing proof, score, and verdict; `gate_check.py` refuses to clear this gate for a passing product with no `evidence_url`. Treat ad longevity and Amazon activity as demand signals, not proof of profitability.

Done when one candidate reaches `SAMPLE_REQUIRED` or `LAUNCH_CANDIDATE` and the rest are documented as backups or `KILLED`. Unlock Gate 2.

### Gate 2 — Supplier and product reality

Compare at least three fulfillment options where available. Verify landed cost by variant and country, processing time, tracked shipping, stock stability, return address, replacement/refund terms, branding restrictions, and integration support.

Prefer the best verified service level, not the lowest unit cost. Treat AutoDS as one optional orchestration layer, not as supplier proof.

Create the supplier outreach, sample order checklist, and test-order scenario. Require the user to inspect the physical sample for quality, size, packaging, instructions, accuracy, and claim support before scaling. A limited pre-sample research/build phase may continue, but label all product facts unverified.

Done when the supplier is selected, costs and shipping are verified, and the sample/test order passes. Unlock Gate 3.

### Gate 3 — Economics and offer

Calculate:

- selling price and average order value;
- product cost, fulfillment, shipping, payment fees, per-order app fees, refund/chargeback allowance, and taxes collected versus owed;
- contribution margin before ads;
- break-even customer acquisition cost and break-even ROAS;
- downside at the approved test cap;
- bundle, quantity break, gift, upsell, guarantee, and shipping offer.

Use the three-times-landed-cost rule only as the first screen. Reject an offer that cannot tolerate realistic ad acquisition costs and refunds. Do not call a paid add-on “insured” unless the underlying protection and customer remedy are real and disclosed.

Record `approved_max_downside` in the ledger. `gate_check.py` rejects a downside that exceeds available test cash or breaches the protected reserve floor set in Gate 0.

Done when one offer has positive contribution margin, a recorded break-even CPA/ROAS, and an approved maximum downside. Unlock Gate 4.

### Gate 4 — Testing store and product page

Build a credible broad-niche testing store with modular product-page sections so later products can be tested without rebuilding the entire storefront.

Create or verify:

- domain and brand system;
- mobile-first homepage and product page;
- outcome-led copy, proof, specifications, variants, bundle, FAQ, and clear CTA;
- contact, tracking, shipping, returns/refunds, privacy, terms, and any required legal pages;
- accurate delivery windows, company contact details, and support path;
- analytics, payment, shipping, taxes, fulfillment location, inventory, and transactional email settings.

Use real policies tied to the selected supplier and jurisdiction. Never publish invented reviews, order counts, certifications, stock scarcity, or delivery promises.

Done when every required page and setting is complete and no placeholder or unsupported claim remains. Unlock Gate 5.

### Gate 5 — Controlled creative system

Create three to five original static ads first unless existing evidence favors another format. Build one control and change one meaningful variable per challenger: hook, visual frame, proof mechanism, or offer. Keep the product, landing page, and measurement window constant when testing creative format.

Use competitor ads to learn structures, not to copy protected assets. Generate fresh imagery and copy. Create a creative register containing hypothesis, audience, variable, asset, headline, CTA, compliance review, launch date, spend, and verdict.

Prepare original video/UGC scripts after the sample arrives. Ask the user only for footage that must exist in the physical world.

Done when the ads are original, policy-reviewed, correctly sized, mapped to hypotheses, and ready for upload. Unlock Gate 6.

### Gate 6 — Launch QA

Verify the full path on mobile and desktop:

`Ad → product page → variant/bundle → cart → checkout → payment → confirmation → fulfillment → tracking → support/refund`

Check domain, SSL, site speed, links, policies, shipping markets, taxes, inventory, discounts, pixel/event deduplication, UTM naming, and conversion events. Place at least one Shopify test order after payment setup changes. Confirm the user has entered sensitive payout and tax details directly.

Done when the test order and tracking events pass and the store is launchable. Unlock Gate 7.

### Gate 7 — Paid test

Use the approved daily cap and total-loss boundary. Choose markets based on verified shipping, returns, language, product fit, and contribution economics; do not default blindly to the US, UK, Canada, and Australia.

Launch a clean test window with a documented campaign/ad-set/ad naming system. Preserve controlled variables. Record spend, impressions, link clicks, landing-page views, add-to-carts, checkouts, purchases, revenue, COGS, refunds, and delivery issues.

Also record `days_running`, `max_test_loss` (the Gate 0 boundary), `currency`, and `revenue_source` (`store`, `platform`, or `blended`). Ad-platform revenue is normally inflated by attribution, so reconcile it against store totals before any scale decision.

Never create or raise a live budget beyond the user's standing authorization.

Done when enough spend or purchases exist to reach a decision threshold. Unlock Gate 8.

### Gate 8 — Diagnose, scale, iterate, or kill

Run `scripts/evaluate_campaign.py` on the latest complete data. A payload with zero purchases must carry `estimated_break_even_cac` or `max_test_loss`, otherwise no kill threshold exists and the script refuses to score it. Diagnose the narrowest bottleneck:

- low click-through: hook/creative;
- clicks but weak landing-page arrival: speed, link, or page load;
- visits but weak add-to-cart: product, offer, trust, or product page;
- carts but weak checkout: price, shipping, trust, or checkout friction;
- checkout but weak purchase: payment or last-step friction;
- purchases but negative contribution: economics, supplier, AOV, refund rate, or acquisition cost.

Scale only when the pessimistic end of the CAC confidence interval still clears break-even, not when the point estimate does. A handful of purchases produces an interval far too wide to justify a budget increase, so the script withholds `SCALE_CONTROLLED` until the evidence supports it and holds through the ad-platform learning phase. Increase budgets in controlled increments within the approved cap and keep a holdout/control. Kill when the precommitted loss threshold is reached without a credible single-variable recovery test.

After a kill, carry forward the reusable store, tracking, supplier findings, and winning creative structures; return to Gate 1 without rebuilding from zero.

Done when the product is `SCALE`, `ITERATE`, or `KILLED` with evidence. A scaled product enters the operating loop below.

## Run the operating loop

Monitor daily revenue, contribution profit, CAC, ROAS, conversion rate, refund/chargeback rate, fulfillment exceptions, shipping time, support volume, and stock risk. Automate fulfillment, tracking notifications, reporting, and routine support only after each rule is proven manually. Read `references/automation-and-human-gates.md` when designing integrations or recurring monitoring.

Escalate safety complaints, threatened disputes, regulator/platform notices, suspected fraud, chargebacks, supplier failure, material delivery delays, or refunds outside the approved rule.

## Return execution, not homework

For substantial turns, return:

1. `DECISION`
2. `WHY THIS WINS`
3. `WHAT GETS COMPLETED NOW`
4. `LEDGER UPDATE`
5. `DONE WHEN`
6. `NEXT GATE`

For every assignment include owner, input, action, output, completion test, and KPI. Complete the agent-owned assignment during the turn whenever tools permit. End with the single user-owned action only when it is truly blocking.

## Load references selectively

- Read `references/jordan-welch-operating-model.md` when applying, explaining, or auditing the course-derived method.
- Read `references/automation-and-human-gates.md` when implementing account integrations, scheduled monitoring, fulfillment, reporting, or support automation.
- Copy `assets/control-ledger-template.json` and `assets/control-ledger-template.md` only when creating a persistent project ledger.
- Run the scripts directly; use `--help` for their input schema.

## Verify before trusting a number

- `scripts/gate_check.py <ledger.json>` derives the current gate and lists blockers. `--advance-to N` exits non-zero when an earlier gate is incomplete, so gate transitions are enforced rather than asserted.
- `scripts/evaluate_product.py` and `scripts/evaluate_campaign.py` report a score breakdown, missing proof, and warnings alongside the verdict. Read those fields; a verdict without its caveats is a misreport.
- Ratings passed to `evaluate_product.py` are judgement, not measurement. More than half the score comes from 0-5 ratings supplied by whoever runs it, so record a source URL and observation date for every rating of 4 or 5 and treat an uncited high rating as unproven.
- `python3 run_checks.py` runs the unit tests and scenario evals. Run it after changing any threshold, weight, or gate condition.
