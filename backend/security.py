"""Small security helpers: password rules for NEW passwords and a simple rate limiter.

The rate limiter keeps counts in memory. That is fine for one backend process
(local development or a single small server). If you later run several backend
processes, switch to a shared store such as Redis (for example with Flask-Limiter).
"""
import threading
import time
from functools import wraps

from flask import request

PASSWORD_MIN = 8
PASSWORD_MAX_BYTES = 72  # bcrypt only uses the first 72 bytes


def password_problem(password):
    """Return a short message if a NEW password is not acceptable, else None.

    Used only when someone sets a new password (register, change password).
    Login never uses this, so existing users with older/shorter passwords can still log in.
    """
    if not isinstance(password, str) or not password:
        return "Password is required"
    if len(password) < PASSWORD_MIN:
        return f"Password must be at least {PASSWORD_MIN} characters"
    if len(password.encode("utf-8")) > PASSWORD_MAX_BYTES:
        return "Password is too long (maximum 72 bytes)"
    if not any(c.isalpha() for c in password):
        return "Password must contain at least one letter"
    if not any(c.isdigit() for c in password):
        return "Password must contain at least one number"
    return None


_hits = {}
_lock = threading.Lock()


def client_ip():
    return request.remote_addr or "unknown"


def rate_limit(name, max_calls, window_seconds, key_func=None, message=None):
    """Allow at most max_calls per window_seconds for each key (default: client IP).

    Returns HTTP 429 with a friendly message when the limit is crossed.
    For per-user limits on protected routes, put this decorator BELOW @jwt_required()
    and pass key_func=get_jwt_identity.
    """

    def decorator(fn):
        @wraps(fn)
        def wrapper(*args, **kwargs):
            key = (name, (key_func() if key_func else client_ip()) or "unknown")
            now = time.monotonic()
            with _lock:
                recent = [t for t in _hits.get(key, []) if now - t < window_seconds]
                if len(recent) >= max_calls:
                    retry = max(1, int(window_seconds - (now - recent[0])))
                    _hits[key] = recent
                    resp = {
                        "message": message
                        or "Too many attempts. Please wait a little and try again."
                    }
                    return resp, 429, {"Retry-After": str(retry)}
                recent.append(now)
                _hits[key] = recent
                if len(_hits) > 5000:  # keep memory small
                    for k in [k for k, v in _hits.items() if not v or now - v[-1] > 3600]:
                        _hits.pop(k, None)
            return fn(*args, **kwargs)

        return wrapper

    return decorator
