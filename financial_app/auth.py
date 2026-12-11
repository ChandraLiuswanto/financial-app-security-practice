"""Sign-in and sessions. Passwords are stored as salted hashes."""
import hashlib
import hmac
import secrets

from . import db

SESSIONS = {}  # token -> user id; cleared when the server restarts


def hash_password(password, salt=None):
    salt = salt or secrets.token_hex(16)
    digest = hashlib.pbkdf2_hmac("sha256", password.encode(), bytes.fromhex(salt), 200_000)
    return digest.hex(), salt


def sign_in(username, password):
    """Return a session token, or None if the username or password is wrong."""
    user = db.query_one("SELECT * FROM users WHERE username = ?", ((username or "").lower(),))
    if user is None:
        return None
    pw_hash, _ = hash_password(password or "", user["salt"])
    if not hmac.compare_digest(pw_hash, user["password_hash"]):
        return None
    token = secrets.token_urlsafe(32)
    SESSIONS[token] = user["id"]
    return token


def sign_out(token):
    SESSIONS.pop(token, None)


def current_user(token):
    """Return {'id', 'username', 'role'} for a session token, or None."""
    user_id = SESSIONS.get(token)
    if user_id is None:
        return None
    return db.query_one("SELECT id, username, role FROM users WHERE id = ?", (user_id,))
