"""Opaque, tamper-proof offer tokens.

A search result carries an encrypted + authenticated token holding the real price details
(including the wholesale price, which customers must not see). A booking request sends the
token back and the server trusts ONLY what is inside it - never a price typed by the client.
"""
import base64
import hashlib
import json
import time

from cryptography.fernet import Fernet, InvalidToken

from app.core.errors import BadRequestError, GoneError


def _fernet(secret: str) -> Fernet:
    key = base64.urlsafe_b64encode(hashlib.sha256(b"veyora-offer-token:" + secret.encode("utf-8")).digest())
    return Fernet(key)


def issue_offer_token(secret: str, payload: dict) -> str:
    raw = json.dumps(payload, separators=(",", ":")).encode("utf-8")
    return _fernet(secret).encrypt(raw).decode("ascii")


def read_offer_token(secret: str, token: str, ttl_seconds: int) -> dict:
    f = _fernet(secret)
    try:
        issued_at = f.extract_timestamp(token.encode("ascii", errors="ignore"))  # also verifies the signature
        payload = f.decrypt(token.encode("ascii", errors="ignore"))
    except (InvalidToken, ValueError):
        raise BadRequestError("The selected flight offer is not valid. Please search again.", code="invalid_offer")
    if time.time() - issued_at > ttl_seconds:
        raise GoneError("The prices for this flight have expired. Please search again.", code="offer_expired")
    try:
        return json.loads(payload)
    except json.JSONDecodeError:
        raise BadRequestError("The selected flight offer is not valid. Please search again.", code="invalid_offer")
