import re
import time
from functools import wraps
from flask import session, redirect, request

HITS = {}


def admin_required(view):
    @wraps(view)
    def wrapper(*args, **kwargs):
        if not session.get("admin"):
            return redirect("/admin/login")
        return view(*args, **kwargs)
    return wrapper


def valid_contact(text):
    if len(text) > 100:
        return False
    email = re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", text)
    phone = re.fullmatch(r"\+?[0-9 ]{8,17}", text)
    return bool(email or phone)


def too_many(action, limit=10, minutes=10):
    key = (action, request.remote_addr)
    now = time.time()
    recent = [t for t in HITS.get(key, []) if now - t < minutes * 60]
    HITS[key] = recent
    if len(recent) >= limit:
        return True
    recent.append(now)
    return False


def forget(action):
    HITS.pop((action, request.remote_addr), None)
