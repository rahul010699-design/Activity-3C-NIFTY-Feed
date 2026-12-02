# 
import json
import random
import base64
import os
import urllib.request
import urllib.error

from datetime import datetime, time, timedelta
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
from zoneinfo import ZoneInfo

IST = ZoneInfo("Asia/Kolkata")

PROJECT_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = PROJECT_DIR / "data"
SNAPSHOT_FILE = DATA_DIR / "latest_snapshot.json"

# Local equivalent of a 30-day Cloud Storage lifecycle policy
ARCHIVE_DIR = DATA_DIR / "raw_snapshots"
RETENTION_DAYS = 30

ALERTER_URL = os.environ.get(
    "ALERTER_URL",
    "http://127.0.0.1:8001/pubsub"
)


def market_is_open():
    now = datetime.now(IST)
    return (
        now.weekday() < 5
        and time(9, 15) <= now.time() <= time(15, 30)
    )


def generate_snapshot():
    nifty = round(26200 + random.uniform(-100, 100), 2)
    vix = round(14.5 + random.uniform(-1.5, 1.5), 2)

    strikes = [
        round(nifty / 50) * 50 + offset
        for offset in (-100, -50, 0, 50, 100)
    ]

    rows = []
    total_call_oi = 0
    total_put_oi = 0

    for strike in strikes:
        call_oi = random.randint(10000, 100000)
        put_oi = random.randint(10000, 100000)

        total_call_oi += call_oi
        total_put_oi += put_oi

        rows.append({
            "strike": strike,
            "call_oi": call_oi,
            "put_oi": put_oi,
            "call_ltp": round(random.uniform(50, 500), 2),
            "put_ltp": round(random.uniform(50, 500), 2),
        })

    return {
        "timestamp": datetime.now(IST).isoformat(),
        "symbol": "NIFTY",
        "data_mode": "MOCK",
        "market_open": market_is_open(),
        "underlying_price": nifty,
        "india_vix": vix,
        "pcr": round(total_put_oi / total_call_oi, 3),
        "total_call_oi": total_call_oi,
        "total_put_oi": total_put_oi,
        "option_chain": rows,
    }


def cleanup_old_snapshots():
    """Delete archived JSON snapshots older than the retention period."""
    ARCHIVE_DIR.mkdir(parents=True, exist_ok=True)

    cutoff = datetime.now(IST) - timedelta(days=RETENTION_DAYS)
    deleted_count = 0

    for file_path in ARCHIVE_DIR.glob("*.json"):
        try:
            snapshot = json.loads(file_path.read_text(encoding="utf-8"))
            timestamp = datetime.fromisoformat(snapshot["timestamp"])

            if timestamp.tzinfo is None:
                timestamp = timestamp.replace(tzinfo=IST)

            if timestamp < cutoff:
                file_path.unlink()
                deleted_count += 1

        except (OSError, ValueError, KeyError, json.JSONDecodeError) as error:
            print(f"[RETENTION] Could not process {file_path.name}: {error}")

    return deleted_count


def save_snapshot(snapshot):
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    ARCHIVE_DIR.mkdir(parents=True, exist_ok=True)

    snapshot_json = json.dumps(snapshot, indent=2)

    # Preserve the existing latest snapshot endpoint
    SNAPSHOT_FILE.write_text(snapshot_json, encoding="utf-8")

    # Archive every collected snapshot separately
    timestamp = datetime.fromisoformat(snapshot["timestamp"])
    filename = timestamp.strftime("%Y%m%d_%H%M%S_%f") + ".json"
    archive_file = ARCHIVE_DIR / filename

    archive_file.write_text(snapshot_json, encoding="utf-8")

    # Apply the 30-day retention rule
    deleted_count = cleanup_old_snapshots()

    return {
        "archive_file": str(archive_file.relative_to(PROJECT_DIR)),
        "retention_days": RETENTION_DAYS,
        "old_files_deleted": deleted_count,
    }


def publish_snapshot_ready(snapshot):
    event = {
        "event": "snapshot_ready",
        "symbol": snapshot["symbol"],
        "timestamp": snapshot["timestamp"],
    }

    encoded_event = base64.b64encode(
        json.dumps(event).encode("utf-8")
    ).decode("utf-8")

    envelope = {
        "message": {
            "data": encoded_event,
            "messageId": "local-" + str(random.randint(100000, 999999)),
        },
        "subscription": "nifty-alerter-sub",
    }

    request = urllib.request.Request(
        ALERTER_URL,
        data=json.dumps(envelope).encode("utf-8"),
        headers={"Content-Type": "application/json"},
        method="POST",
    )

    try:
        with urllib.request.urlopen(request, timeout=5) as response:
            result = json.loads(response.read().decode("utf-8"))
            return {
                "published": True,
                "alerter_response": result,
            }

    except (urllib.error.URLError, TimeoutError) as error:
        return {
            "published": False,
            "error": str(error),
        }


class FeedHandler(BaseHTTPRequestHandler):

    def send_json(self, status, data):
        body = json.dumps(data, indent=2).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        if self.path == "/health":
            self.send_json(200, {
                "status": "healthy",
                "service": "nifty-feed",
                "data_mode": "MOCK",
            })

        elif self.path == "/latest":
            if not SNAPSHOT_FILE.exists():
                self.send_json(404, {
                    "error": "No snapshot available. Call POST /collect first."
                })
                return

            snapshot = json.loads(
                SNAPSHOT_FILE.read_text(encoding="utf-8")
            )
            self.send_json(200, snapshot)

        else:
            self.send_json(404, {"error": "Endpoint not found"})

    def do_POST(self):
        if self.path == "/collect":
            snapshot = generate_snapshot()
            storage_result = save_snapshot(snapshot)

            publish_result = publish_snapshot_ready(snapshot)

            self.send_json(200, {
                "status": "success",
                "message": "Mock NIFTY snapshot collected",
                "snapshot": snapshot,
                "local_archive": storage_result,
                "notification": publish_result,
            })

        else:
            self.send_json(404, {"error": "Endpoint not found"})

    def log_message(self, format, *args):
        print(f"[FEED] {self.address_string()} - {format % args}")


if __name__ == "__main__":
    server = HTTPServer(("0.0.0.0", 8000), FeedHandler)

    print("NIFTY Mock Feed running on port 8000")
    print("Endpoints: GET /health | POST /collect | GET /latest")
    print("Local archive:", ARCHIVE_DIR)
    print("Retention period:", RETENTION_DAYS, "days")
    print("Alerter destination:", ALERTER_URL)

    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nStopping NIFTY Mock Feed...")
        server.server_close()
