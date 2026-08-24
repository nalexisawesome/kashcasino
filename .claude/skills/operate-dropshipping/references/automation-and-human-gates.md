# Automation and human gates

## Table of contents

1. Autonomy contract
2. Process map
3. Recommended automations
4. Data model
5. Failure handling

## Autonomy contract

Use standing approvals to minimize interruptions. Define each approval with a product/store, allowed action, market, claims version, spend cap, expiration or completion condition, and escalation rule.

Never automate a process that has not passed manually at least once. Log every live mutation and verify the resulting state.

## Process map

| Work | Agent completes | Human supplies or approves | Stop condition |
| --- | --- | --- | --- |
| Product research | Candidate discovery, evidence, scoring, recommendation | Category exclusions only if absent and material | No compliant/economic candidate |
| Supplier selection | Comparisons, outreach, landed-cost model, test checklist | Login/2FA and physical sample inspection | Unsupported claims, bad sample, unclear returns |
| Brand and offer | Names, positioning, pricing model, bundle, copy | Trademark/legal judgment if needed; final claims | Negative contribution margin |
| Store | Page architecture, copy, images, QA, change list | Sensitive identity, payout, tax, and account data | Placeholder, broken checkout, unsupported promise |
| Creative | Original statics, scripts, hypotheses, compliance pass | Physical footage or claim confirmation | Copyright, safety, or policy risk |
| Paid launch | Campaign build and bounded test after authorization | Maximum loss and spend authorization | Cap reached or account/platform issue |
| Optimization | Metric analysis, diagnosis, scale/kill decision | Approval only outside standing cap | Insufficient data or exception |
| Fulfillment | Routine order routing, tracking, notifications | Exception policy | Supplier failure, fraud, delay, dispute |
| Support | Categorize, retrieve order facts, draft routine reply | Refund/chargeback/safety exception | Threat, regulator notice, high-value exception |

## Recommended automations

### Product radar

Trigger on a chosen cadence. Collect candidate URLs, first-seen date, active-ad duration, marketplace activity, selling price, landed cost, shipping, risk flags, and product score. Deduplicate by product mechanism, not only title. Send only candidates above the research threshold to the operator.

### Supplier monitor

Track variant cost, stock, processing time, estimated delivery, carrier, ratings, and return terms. Alert on cost changes that reduce contribution margin, stockouts, shipping slippage, or material review deterioration.

### Order and tracking loop

Use the store's new-order event to validate payment/fraud state, route an approved order to fulfillment, store supplier order ID, ingest tracking, send transactional updates, and flag exceptions. Do not auto-fulfill high-risk orders without an explicit fraud rule.

### Daily KPI packet

At the account's reporting cutoff, combine store and ad-platform data by campaign, ad set, ad, creative, landing page, product, and country. Include revenue, refunds, contribution profit, spend, CAC, ROAS, conversion stages, stock, shipping exceptions, and support volume. Run `evaluate_campaign.py` and return one action: hold, creative fix, page/offer fix, checkout fix, controlled scale, or kill.

### Support triage

Classify messages into order status, address change, cancellation, return, refund, product issue, safety issue, dispute threat, or other. Draft from verified order/tracking data. Auto-send only low-risk templates whose facts are complete. Escalate money movement, threats, safety, missing facts, or policy exceptions.

## Data model

Keep these stable identifiers:

- `product_id`, `variant_id`, `supplier_id`
- `creative_id`, `hypothesis_id`, `landing_page_version`
- `campaign_id`, `adset_id`, `ad_id`
- `order_id`, `supplier_order_id`, `tracking_id`
- observation timestamp and source URL for research facts
- currency and market for every monetary metric
- gross revenue, discounts, refunds, tax, COGS, shipping, fees, ad spend, and contribution profit as separate fields

Never mix currencies or gross revenue with net contribution.

## Failure handling

- Retry read-only retrieval safely; do not retry a money-moving or publishing action without checking whether it already succeeded.
- On partial failure, stop downstream steps and preserve the last verified state.
- On stale supplier or policy data, re-verify before publishing or spending.
- On missing tracking, shipping delay, or supplier stockout, pause affected ads if the approved rule allows it; otherwise escalate immediately.
- On analytics discrepancies, use platform source-of-truth totals, mark attribution differences, and avoid scaling until the direction is clear.
