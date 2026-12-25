#!/usr/bin/env python3
"""Send a signed sample Apilot Signal webhook event to test an n8n or Make receiver."""
from __future__ import annotations

import argparse
import hashlib
import hmac
import json
import sys
import time
import urllib.error
import urllib.request
from datetime import datetime, timezone


SAMPLES = {
    "buybox": {
        "event_id": "sig_test_buybox_001",
        "signal": "buybox.changed",
        "category": "buybox",
        "severity": "critical",
        "marketplace": "US",
        "asin": "B0TEST1234",
        "headline": "Buy Box owner changed from Brand Direct to Unauthorized FBM Seller",
        "old_value": "Brand Direct ($29.99)",
        "new_value": "Unauthorized FBM ($26.49)",
        "evidence": {
            "offer_count": 4,
            "seller_id": "A3UNAUTHSELLER",
            "title": "Sample Brand Product 2-Pack",
        },
    },
    "map": {
        "event_id": "sig_test_map_001",
        "signal": "price.undercut",
        "category": "map",
        "severity": "warning",
        "marketplace": "US",
        "asin": "B0TEST1234",
        "headline": "New-condition offer detected $3.50 below $29.99 MAP floor",
        "old_value": "$29.99",
        "new_value": "$26.49",
        "evidence": {
            "seller_id": "A3RESELLER99",
            "condition": "New",
        },
    },
    "suppression": {
        "event_id": "sig_test_suppressed_001",
        "signal": "buybox.suppressed",
        "category": "buybox",
        "severity": "critical",
        "marketplace": "GB",
        "asin": "B0TEST5678",
        "headline": "Buy Box suppressed on product detail page",
        "old_value": "Brand Direct ($29.99)",
        "new_value": "Buy Box Suppressed",
        "evidence": {
            "title": "Sample UK Listing",
        },
    },
}


def main() -> int:
    parser = argparse.ArgumentParser(description="Send a signed test Apilot Signal webhook.")
    parser.add_argument("--url", required=True, help="Target n8n or Make webhook URL")
    parser.add_argument("--secret", required=True, help="Channel HMAC-SHA256 signing secret")
    parser.add_argument(
        "--sample",
        choices=sorted(SAMPLES.keys()),
        default="buybox",
        help="Sample event type to send (default: buybox)",
    )
    args = parser.parse_args()

    payload = dict(SAMPLES[args.sample])
    payload["created_at"] = datetime.now(timezone.utc).isoformat()
    raw_body = json.dumps(payload, separators=(",", ":")).encode("utf-8")

    timestamp = str(int(time.time()))
    event_id = payload["event_id"]
    signed_message = timestamp.encode("utf-8") + b"." + event_id.encode("utf-8") + b"." + raw_body
    digest = hmac.new(args.secret.encode("utf-8"), signed_message, hashlib.sha256).hexdigest()

    req = urllib.request.Request(
        args.url,
        data=raw_body,
        method="POST",
        headers={
            "Content-Type": "application/json",
            "User-Agent": "Apilot-Signal-Test-Client/1.0",
            "X-Apilot-Timestamp": timestamp,
            "X-Apilot-Event-Id": event_id,
            "X-Apilot-Signature": f"sha256={digest}",
        },
    )

    try:
        with urllib.request.urlopen(req, timeout=15) as resp:
            body = resp.read().decode("utf-8", "replace")
            print(f"HTTP {resp.status}: {body[:300]}")
            return 0
    except urllib.error.HTTPError as exc:
        err_body = exc.read().decode("utf-8", "replace")
        print(f"HTTP {exc.code}: {err_body[:300]}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
