"""Typed extraction boundary. The remote endpoint receives only the two public fixtures."""

from datetime import datetime, timezone
import hashlib
import http.client
import json
import os
from pathlib import Path
import re
import ssl
import time
from typing import Protocol
from urllib.parse import urlsplit

from roadmap import ROOT
from .lean import demo_risk

SAMPLES = Path(__file__).parent / "samples"
ASOF = "2025-04-25T08:00:00Z"
# Control totals from the independent demo ledger. Locked fee 125 bp.
CONTRACT = {"fee_bps": 125, "settled_vnd": 1185000, "limit_vnd": 65000000}
PUBLIC = {
    "clean": "dea8aeb23bd5a78c57eda81a47476344bd7599b2b1815365d17edb2d43aaf878",
    "dirty": "1c1c9fd2aa002710b8f13c548447fd8beee85e600157d256624f772d87cb3a56",
}


def unique(pairs):
    data = dict(pairs)
    if len(data) != len(pairs):
        raise ValueError("Duplicate field")
    return data


def sample(name):
    if name not in PUBLIC:
        raise ValueError("Unknown fixture")
    raw = (SAMPLES / (name + ".json")).read_bytes().replace(b"\r\n", b"\n")
    if hashlib.sha256(raw).hexdigest() != PUBLIC[name]:
        raise ValueError("Fixture changed")
    return json.loads(raw, object_pairs_hook=unique)


class LLMClient(Protocol):
    def extract(self, doc: dict) -> dict: ...


class Mock:
    def extract(self, doc):
        return doc


def settings():
    path = ROOT / ".env"
    env = {}
    if path.is_file():
        for line in path.read_text().splitlines():
            key, _, v = line.partition("=")
            if key.strip().startswith("PREAUDIT_"):
                env[key.strip()] = v.strip()
    return {
        k: os.environ.get(k, env.get(k, ""))
        for k in ("PREAUDIT_URL", "PREAUDIT_TOKEN", "PREAUDIT_LIVE")
    }


def post(url, token, payload, timeout):
    conn = http.client.HTTPSConnection(url.hostname, url.port, timeout=timeout)
    try:
        conn.request(
            "POST",
            url.path or "/",
            payload,
            {"Content-Type": "application/json", "Authorization": "Bearer " + token},
        )
        response = conn.getresponse()
        data = response.read(16385)
        if len(data) > 16384:
            raise ValueError("Oversize response")
        return response.status, data
    finally:
        conn.close()


class Remote:
    def __init__(self, config=None, send=post):
        self.config = settings() if config is None else config
        self.send = send

    def extract(self, doc):
        url = urlsplit(self.config["PREAUDIT_URL"])
        token = self.config["PREAUDIT_TOKEN"]
        if (
            url.scheme != "https"
            or not url.hostname
            or url.username is not None
            or url.query
            or url.fragment
            or not token
            or not token.isascii()
            or not token.isprintable()
        ):
            raise ValueError("Invalid endpoint")
        payload = json.dumps(doc, sort_keys=True, allow_nan=False).encode()
        if payload not in [
            json.dumps(sample(k), sort_keys=True).encode() for k in PUBLIC
        ]:
            raise ValueError("Fixture only")
        for attempt in range(3):
            try:
                status, body = self.send(url, token, payload, 3)
                if status == 200:
                    return json.loads(body, object_pairs_hook=unique)
                if status not in (429, 500, 502, 503, 504):
                    raise ValueError("Remote rejected")
            except ssl.SSLError:
                raise
            except (TimeoutError, ConnectionError, http.client.IncompleteRead):
                pass
            if attempt < 2:
                time.sleep(0.05 * (2**attempt))
        raise TimeoutError


def timestamp(s):
    if not isinstance(s, str) or not re.fullmatch(
        r"\d{4}-\d\d-\d\dT\d\d:\d\d:\d\dZ", s
    ):
        raise ValueError("UTC required")
    return datetime.fromisoformat(s[:-1]).replace(tzinfo=timezone.utc)


def check(doc):
    if not isinstance(doc, dict) or set(doc) != set(CONTRACT) | {
        "bookings",
        "outlays",
        "asof",
        "evidence",
    }:
        return "SCHEMA"
    if doc["evidence"] != "DEMO-001" or doc["asof"] != ASOF:
        return "EVIDENCE"
    for k, v in CONTRACT.items():
        if type(doc[k]) is not int or doc[k] != v:
            return "TERMS"
    for k, cap in (("bookings", 12), ("outlays", 3)):
        items = doc[k]
        if type(items) is not list or not 1 <= len(items) <= cap:
            return "COUNT"
        for x in items:
            if (
                type(x) is not dict
                or set(x) != {"vnd", "confirmed_at", "status"}
                or type(x["vnd"]) is not int
                or not 0 < x["vnd"] <= 65_000_000
                or x["status"] != "confirmed"
            ):
                return "NOTICE"
            try:
                lag = (timestamp(ASOF) - timestamp(x["confirmed_at"])).total_seconds()
            except ValueError:
                return "TIMESTAMP"
            if not 0 <= lag <= 86400:
                return "TIMESTAMP"
    gross = sum(x["vnd"] for x in doc["bookings"])
    if gross - (gross * doc["fee_bps"] + 5000) // 10000 != doc["settled_vnd"]:
        return "LEDGER"
    return ""


class DocExtractor:
    def __init__(self, client: LLMClient):
        self.client = client

    def evaluate(self, doc, risk=demo_risk):
        stopped = dict(status="ABSTAIN", execution=False, risk=None)
        try:
            original = json.dumps(doc, sort_keys=True, allow_nan=False)
            extracted = self.client.extract(doc)
            reason = check(extracted)
            if reason:
                return dict(stopped, reason=reason)
            if json.dumps(extracted, sort_keys=True, allow_nan=False) != original:
                return dict(stopped, reason="SOURCE_MISMATCH")
        except Exception:
            return dict(stopped, reason="EXTRACTION")
        try:
            decision = risk(extracted)
            if (
                set(decision) != {"requested", "reserve", "probability"}
                or type(decision["reserve"]) is not int
                or type(decision["requested"]) is not int
                or decision["requested"] != decision["reserve"]
                or not 0 <= decision["reserve"] <= extracted["limit_vnd"] // 1_000_000
                or type(decision["probability"]) not in (float, int)
                or not 0 <= decision["probability"] <= 1
            ):
                return dict(stopped, reason="RISK_LIMIT")
        except Exception:
            return dict(stopped, reason="RISK_ERROR")
        return dict(status="SHADOW", execution=False, reason="VERIFIED", risk=decision)
