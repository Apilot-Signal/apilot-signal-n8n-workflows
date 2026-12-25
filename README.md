# Apilot Signal Automation Workflows (n8n & Make.com)

Ready-to-import **n8n** and **Make.com** blueprints for automating Amazon Buy Box defense, unauthorized seller escalation, MAP violation compliance logging, and catalog alert routing with [Apilot Signal](https://apilot.co).

Every template verifies Apilot Signal's **HMAC-SHA256** webhook signature over the exact raw request bytes and enforces a 5-minute replay window before routing events downstream.

## Included Blueprints

| File | Platform | Purpose |
| --- | --- | --- |
| [`n8n/n8n-apilot-signal-alert-router.json`](n8n/n8n-apilot-signal-alert-router.json) | n8n | Verifies HMAC-SHA256 and routes `buybox` / `sellers` / `seller` / `critical` alerts to Slack + incident tickets, `map` alerts to a compliance queue, and all other diffs to an audit log. |
| [`n8n/n8n-apilot-buybox-hijacker-escalation.json`](n8n/n8n-apilot-buybox-hijacker-escalation.json) | n8n | Filters Buy Box takeovers, unauthorized seller entries, and listing suppressions; optionally enriches with `GET /api/v1/products/{marketplace}/{asin}` (Scale plan); dispatches Slack Block Kit + on-call webhook alerts. |
| [`n8n/n8n-apilot-map-violation-evidence-ledger.json`](n8n/n8n-apilot-map-violation-evidence-ledger.json) | n8n | Filters MAP violations and price undercuts, builds structured UTC evidence rows with live Amazon PDP links, appends to Airtable / Google Sheets, and dispatches a compliance summary. |
| [`make/make-apilot-signal-webhook-blueprint.json`](make/make-apilot-signal-webhook-blueprint.json) | Make.com | Custom Webhook with JSON pass-through + HMAC-SHA256 verification filter + Router splitting critical / Buy Box / seller / MAP events from standard catalog, keyword, and review diffs. |

## Webhook Signing Contract

When you add a **Signed Webhook (JSON)** channel in Apilot Signal (**Settings -> Delivery Channels**, available on Automation and Scale plans), every outbound `POST` carries three headers:

- `X-Apilot-Timestamp`: Unix epoch seconds when the request was signed
- `X-Apilot-Event-Id`: Unique public event identifier (e.g. `sig_...`)
- `X-Apilot-Signature`: `sha256=<hex>` computed using HMAC-SHA256 with your channel signing secret over:

```text
{X-Apilot-Timestamp}.{X-Apilot-Event-Id}.{raw_request_body_utf8}
```

### Top-Level JSON Payload

```json
{
  "event_id": "sig_...",
  "signal": "buybox.changed",
  "category": "buybox",
  "severity": "critical",
  "marketplace": "US",
  "asin": "B0...",
  "headline": "Buy Box owner changed",
  "old_value": "Brand Direct ($29.99)",
  "new_value": "Unauthorized FBM ($26.49)",
  "evidence": {},
  "created_at": "2026-12-25T12:00:00+00:00"
}
```

Live `category` values emitted by Apilot Signal include `buybox`, `sellers`, `seller`, `map`, `listing`, `reviews`, `bsr`, `keyword`, `digest`, and `system`.

## Quick Setup (n8n Cloud & Self-Hosted 2.0)

None of the n8n templates require `$env` variables, so they work out of the box on both **n8n Cloud** and **self-hosted n8n 2.0**:

1. In n8n, open **Workflows -> Import from File** and choose any JSON file under `n8n/`.
2. Confirm **Options -> Raw Body** is enabled on the **Apilot Signed Webhook** node so HMAC hashes the exact request bytes.
3. Open the **Verify HMAC** Code node and replace `REPLACE_WITH_APILOT_WEBHOOK_SECRET` with your channel signing secret from **Apilot Signal -> Settings -> Delivery Channels**.
4. Open the **Destination Config** Set node and replace the `REPLACE_WITH_...` destination URLs (and optional Scale REST API `apilot_client_id` / `apilot_access_token` fields if using enrichment).
5. Activate the workflow and paste the production webhook URL into **Apilot Signal -> Settings -> Delivery Channels**.

## Quick Setup (Make.com)

1. In Make.com, create a new scenario, open **More -> Import Blueprint**, and upload `make/make-apilot-signal-webhook-blueprint.json`.
2. Open Module 1 (**Custom Webhook**), create or select a webhook hook, and enable both **Get request headers** and **JSON pass-through** (so the raw body stays intact in `value`).
3. Open Module 2 (**Set multiple variables**) and replace `REPLACE_WITH_APILOT_WEBHOOK_SECRET` with your channel signing secret.
4. Connect your Slack / HTTP / Google Sheets targets and turn the scenario on.

## Local Signed Webhook Test Script

Test your n8n or Make receiver before connecting live monitors using the zero-dependency Python 3 script in `scripts/send_test_webhook.py`:

```bash
python3 scripts/send_test_webhook.py \
  --url "https://your-n8n-or-make-webhook-url" \
  --secret "whsec_your_test_secret" \
  --sample buybox
```

Available `--sample` values: `buybox`, `map` (`price.undercut`), `suppression` (`buybox.suppressed`).

## Links & Documentation

- **Full Setup Guide:** [apilot.co/amazon-n8n-make-webhook-automation](https://apilot.co/amazon-n8n-make-webhook-automation)
- **REST API & Webhook Reference:** [apilot.co/amazon-monitoring-api](https://apilot.co/amazon-monitoring-api)
- **Interactive Demo (no signup):** [apilot.co/demo](https://apilot.co/demo)
- **Free & Paid Plans:** [apilot.co/pricing](https://apilot.co/pricing)

## License

MIT License (c) 2026 APILOT LTD.
