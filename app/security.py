import base64
import hashlib
import hmac
import json
import os
import secrets
import time


SECRET_KEY = os.getenv("ZZUMC_SECRET_KEY", "dev-change-me")
PBKDF2_ROUNDS = 240_000


def hash_password(password: str) -> str:
    salt = secrets.token_hex(16)
    digest = hashlib.pbkdf2_hmac(
        "sha256",
        password.encode("utf-8"),
        salt.encode("utf-8"),
        PBKDF2_ROUNDS,
    ).hex()
    return f"pbkdf2_sha256${PBKDF2_ROUNDS}${salt}${digest}"


def verify_password(password: str, stored: str) -> bool:
    try:
      scheme, rounds, salt, expected = stored.split("$", 3)
    except ValueError:
      return False
    if scheme != "pbkdf2_sha256":
      return False
    digest = hashlib.pbkdf2_hmac(
        "sha256",
        password.encode("utf-8"),
        salt.encode("utf-8"),
        int(rounds),
    ).hex()
    return hmac.compare_digest(digest, expected)


def token_hash(token: str) -> str:
    return hashlib.sha256(token.encode("utf-8")).hexdigest()


def _b64(data: bytes) -> str:
    return base64.urlsafe_b64encode(data).rstrip(b"=").decode("ascii")


def _unb64(value: str) -> bytes:
    return base64.urlsafe_b64decode(value + "=" * (-len(value) % 4))


def create_token(payload: dict, expires_in: int) -> str:
    header = {"alg": "HS256", "typ": "JWT"}
    body = {**payload, "exp": int(time.time()) + expires_in}
    head = _b64(json.dumps(header, separators=(",", ":")).encode("utf-8"))
    data = _b64(json.dumps(body, separators=(",", ":")).encode("utf-8"))
    signature = hmac.new(SECRET_KEY.encode("utf-8"), f"{head}.{data}".encode("ascii"), hashlib.sha256).digest()
    return f"{head}.{data}.{_b64(signature)}"


def decode_token(token: str) -> dict | None:
    try:
        head, data, sig = token.split(".", 2)
        expected = hmac.new(SECRET_KEY.encode("utf-8"), f"{head}.{data}".encode("ascii"), hashlib.sha256).digest()
        if not hmac.compare_digest(_b64(expected), sig):
            return None
        payload = json.loads(_unb64(data))
        if int(payload.get("exp", 0)) < int(time.time()):
            return None
        return payload
    except Exception:
        return None


def has_permission(permissions: list[str], permission: str) -> bool:
    if "*" in permissions:
        return True
    if permission in permissions:
        return True
    module = permission.split(":", 1)[0]
    return f"{module}:*" in permissions
