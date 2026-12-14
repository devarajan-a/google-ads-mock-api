#!/usr/bin/env python3
"""Local Google Ads Search API mock; uses only the Python standard library."""

from __future__ import annotations

import hmac
import json
import os
import re
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

ROOT = Path(__file__).resolve().parent
RESPONSE_FILE = ROOT / "google_ads_response.json"
GOOGLE_ADS_API_VERSION = os.environ.get("GOOGLE_ADS_API_VERSION", "v26")
ACCESS_TOKEN = os.environ.get("GOOGLE_ADS_MOCK_ACCESS_TOKEN", "dev-google-ads-token")
HOST = os.environ.get("GOOGLE_ADS_MOCK_HOST", "127.0.0.1")
PORT = int(os.environ.get("GOOGLE_ADS_MOCK_PORT", "8002"))
SEARCH_PATH = re.compile(
    r"^/" + re.escape(GOOGLE_ADS_API_VERSION)
    + r"/customers/\d+/googleAds:search$"
)


class GoogleAdsMockHandler(BaseHTTPRequestHandler):
    server_version = "GoogleAdsSearchMock/1.0"

    def _send_json(self, status: int, payload: object) -> None:
        body = json.dumps(payload, indent=2).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("X-Google-Ads-API-Version", GOOGLE_ADS_API_VERSION)
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self) -> None:
        if self.path == "/health":
            self._send_json(200, {"ok": True, "service": "google-ads-search-mock"})
            return
        self._send_json(404, {"error": {"message": "Unknown Google Ads mock endpoint"}})

    def do_POST(self) -> None:
        path = self.path.split("?", 1)[0]
        if not SEARCH_PATH.fullmatch(path):
            self._send_json(404, {"error": {"message": "Unknown Google Ads mock endpoint"}})
            return

        authorization = self.headers.get("Authorization", "")
        scheme, separator, supplied_token = authorization.partition(" ")
        if (
            not separator
            or scheme.lower() != "bearer"
            or not hmac.compare_digest(supplied_token.strip(), ACCESS_TOKEN)
        ):
            self._send_json(
                401,
                {"error": {"message": "Invalid or missing bearer access token"}},
            )
            return

        try:
            content_length = int(self.headers.get("Content-Length", "0"))
            request_body = self.rfile.read(content_length) if content_length else b"{}"
            parsed_request = json.loads(request_body)
            if not isinstance(parsed_request, dict):
                raise ValueError("request body must be a JSON object")
        except (ValueError, json.JSONDecodeError) as exc:
            self._send_json(400, {"error": {"message": f"Invalid JSON request body: {exc}"}})
            return

        try:
            with RESPONSE_FILE.open("r", encoding="utf-8") as response_file:
                payload = json.load(response_file)
            if not isinstance(payload, dict) or not isinstance(payload.get("results"), list):
                raise ValueError('google_ads_response.json must contain a "results" array')
        except (OSError, json.JSONDecodeError, ValueError) as exc:
            self._send_json(
                500,
                {"error": {"message": f"Could not load google_ads_response.json: {exc}"}},
            )
            return

        self._send_json(200, payload)

    def log_message(self, fmt: str, *args: object) -> None:
        # The bearer token is in a header and is not written to the request log.
        print(f"{self.address_string()} - {fmt % args}")


if __name__ == "__main__":
    print(f"Google Ads mock listening at http://{HOST}:{PORT}")
    print(
        "Request: POST "
        f"/{GOOGLE_ADS_API_VERSION}/customers/1234567890/googleAds:search"
    )
    print("Use 'dev-google-ads-token' unless GOOGLE_ADS_MOCK_ACCESS_TOKEN is set.")
    ThreadingHTTPServer((HOST, PORT), GoogleAdsMockHandler).serve_forever()