# radar_server.py
# Serves the Garage Radar page and its data. Built-in Python only, nothing to install.
#
# Run:  python radar_server.py     then open http://localhost:8765

import json
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlparse

import pandas as pd

from autopilot import build_digest
from garage_radar import HISTORY_FILE, WARN_KM, build_fleet, cars_hitting_line
from km_wachter import SERVICE_INTERVAL_KM, WARN_AT_PERCENT

PORT = 8765
PAGE = Path(__file__).with_name("radar.html")


def fleet_payload(intensity: float = 1.0, days: int = 14) -> dict:
    """Return the ranked fleet and the headline numbers as plain data for the page."""
    fleet = build_fleet(pd.read_csv(HISTORY_FILE), intensity)
    columns = ["car_id", "risk", "wear_percent", "due_now", "days_to_flag", "check_data",
               "km_since_service", "avg_daily_km", "load_factor"]
    return {
        "rule": {"interval_km": SERVICE_INTERVAL_KM, "warn_percent": WARN_AT_PERCENT, "warn_km": WARN_KM},
        "intensity": intensity,
        "days": days,
        "summary": {
            "cars": len(fleet),
            "due_now": int(fleet["due_now"].sum()),
            "hitting_line": cars_hitting_line(fleet, days),
            "suspect_data": int(fleet["check_data"].sum()),
        },
        "cars": json.loads(fleet[columns].round(2).to_json(orient="records")),
    }


def digest_payload(intensity: float = 1.0) -> dict:
    """Return tomorrow morning's message for the page (a preview, nothing is sent)."""
    return build_digest(build_fleet(pd.read_csv(HISTORY_FILE), intensity))


class RadarHandler(BaseHTTPRequestHandler):
    def _send(self, status: int, body: bytes, content_type: str) -> None:
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self) -> None:
        url = urlparse(self.path)
        if url.path == "/api/fleet":
            query = parse_qs(url.query)
            try:
                intensity = min(max(float(query.get("intensity", ["1.0"])[0]), 0.1), 5.0)
                days = min(max(int(query.get("days", ["14"])[0]), 1), 365)
            except ValueError:
                self._send(400, b'{"error": "intensity must be a number and days a whole number"}',
                           "application/json")
                return
            self._send(200, json.dumps(fleet_payload(intensity, days)).encode(), "application/json")
        elif url.path == "/api/digest":
            try:
                intensity = min(max(float(parse_qs(url.query).get("intensity", ["1.0"])[0]), 0.1), 5.0)
            except ValueError:
                self._send(400, b'{"error": "intensity must be a number"}', "application/json")
                return
            self._send(200, json.dumps(digest_payload(intensity)).encode(), "application/json")
        elif url.path in ("/", "/index.html") and PAGE.exists():
            self._send(200, PAGE.read_bytes(), "text/html; charset=utf-8")
        else:
            self._send(404, b"Not found", "text/plain")

    def log_message(self, format: str, *args) -> None:
        pass                                    # keep the console quiet during a demo


def main() -> None:
    server = HTTPServer(("127.0.0.1", PORT), RadarHandler)
    print(f"Garage Radar running at http://localhost:{PORT}  (Ctrl+C to stop)")
    server.serve_forever()


if __name__ == "__main__":
    main()
