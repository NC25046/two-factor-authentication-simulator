"""Authentication rules, independent of the desktop interface.

Everything is in memory: closing the simulator resets accounts and audit events.
"""

from dataclasses import dataclass
from datetime import datetime, timezone
import hashlib
import hmac
import secrets
import time

import pyotp


@dataclass
class User:
    salt: bytes
    password_hash: bytes
    otp_secret: str
    failures: int = 0
    locked_until: float = 0
    last_used_step: int = -1


@dataclass(frozen=True)
class Result:
    ok: bool
    message: str


@dataclass(frozen=True)
class Event:
    time: str
    username: str
    stage: str
    outcome: str
    detail: str


class AuthService:
    """Single-session teaching model; not a production identity service."""

    MAX_FAILURES = 3
    LOCK_SECONDS = 30
    CHALLENGE_SECONDS = 120
    OTP_INTERVAL = 30
    HASH_ITERATIONS = 600_000

    def __init__(self, clock=time.time):
        self.clock = clock  # Tests inject a controllable clock; no sleeping needed.
        self.users = {}
        self.events = []
        self.pending_user = None
        self.challenge_deadline = 0
        self.authenticated_user = None

    def _hash(self, password, salt):
        return hashlib.pbkdf2_hmac(
            "sha256", password.encode("utf-8"), salt, self.HASH_ITERATIONS
        )

    def register(self, username, password):
        username = username.strip()
        if not username or len(username) > 40 or not all(
            char.isascii() and (char.isalnum() or char in "_.-")
            for char in username
        ):
            return Result(False, "Use 1–40 letters, numbers, underscores, dots or hyphens.")
        if len(password) < 8 or len(password) > 128:
            return Result(False, "Use a practice password between 8 and 128 characters.")
        if username in self.users:
            return Result(False, "That username already exists in this session.")
        salt = secrets.token_bytes(16)
        self.users[username] = User(salt, self._hash(password, salt), pyotp.random_base32())
        self._log(username, "Enrollment", "Info", "Practice account created")
        return Result(True, "Account created. Start with the password step.")

    def _log(self, username, stage, outcome, detail):
        timestamp = datetime.fromtimestamp(self.clock(), timezone.utc).strftime("%H:%M:%S UTC")
        self.events.append(Event(timestamp, username[:40], stage, outcome, detail))

    def _clear_session(self):
        self.pending_user = None
        self.challenge_deadline = 0
        self.authenticated_user = None

    def logout(self):
        username = self.authenticated_user or self.pending_user
        self._clear_session()
        if username:
            self._log(username, "Session", "Info", "Logged out / challenge cancelled")

    def _failure(self, username, stage, detail):
        user = self.users[username]
        user.failures += 1
        self._log(username, stage, "Failure", detail)
        if user.failures >= self.MAX_FAILURES:
            user.locked_until = self.clock() + self.LOCK_SECONDS
            self._clear_session()
            self._log(username, "Lockout", "Info", "Three failures; locked for 30 seconds")
            return Result(False, "Three failed checks. Account locked for 30 seconds.")
        return Result(False, f"{detail}. {self.MAX_FAILURES - user.failures} attempt(s) before lockout.")

    def _locked(self, user):
        if user.locked_until > self.clock():
            return True
        if user.locked_until:
            user.locked_until = 0
            user.failures = 0
        return False

    def check_password(self, username, password):
        # Starting over always removes any previous first-factor authorization.
        self._clear_session()
        username = username.strip()
        user = self.users.get(username)
        if user is None:
            self._log(username, "Password", "Failure", "Invalid username or password")
            return Result(False, "Invalid username or password.")
        if self._locked(user):
            self._log(username, "Password", "Blocked", "Account is temporarily locked")
            return Result(False, "Account locked. Wait 30 seconds from the lockout and retry.")
        if len(password) > 128 or not hmac.compare_digest(self._hash(password, user.salt), user.password_hash):
            return self._failure(username, "Password", "Invalid username or password")
        # A correct password alone must NOT reset repeated OTP failures.
        self.pending_user = username
        self.challenge_deadline = self.clock() + self.CHALLENGE_SECONDS
        self._log(username, "Password", "Passed", "First factor accepted; OTP still required")
        return Result(True, "Password accepted. Enter the six-digit authenticator code.")

    def verify_otp(self, code):
        username = self.pending_user
        if username is None:
            self._log("—", "OTP", "Blocked", "Password step required")
            return Result(False, "Complete the password step first.")
        user = self.users[username]
        now = self.clock()
        if self._locked(user):
            self._clear_session()
            self._log(username, "OTP", "Blocked", "Account is temporarily locked")
            return Result(False, "Account is temporarily locked.")
        if now >= self.challenge_deadline:
            self._clear_session()
            self._log(username, "OTP", "Failure", "Two-minute challenge expired")
            return Result(False, "Login challenge expired. Enter your password again.")
        code = code.strip()
        if len(code) != 6 or not code.isascii() or not code.isdigit():
            return self._failure(username, "OTP", "Enter exactly six digits")
        totp = pyotp.TOTP(user.otp_secret, interval=self.OTP_INTERVAL)
        if not totp.verify(code, for_time=now, valid_window=0):
            return self._failure(username, "OTP", "Incorrect or expired code")
        step = int(now // self.OTP_INTERVAL)
        if step <= user.last_used_step:
            return self._failure(username, "OTP", "Code already used; wait for a new code")
        user.last_used_step = step
        user.failures = 0
        self.pending_user = None
        self.challenge_deadline = 0
        self.authenticated_user = username
        self._log(username, "OTP", "Success", "Both factors verified; access granted")
        return Result(True, f"Access granted. Welcome, {username}!")

    def simulator_code(self, username):
        """Teaching-only authenticator display: never expose this in a real login UI."""
        user = self.users[username]
        now = self.clock()
        code = pyotp.TOTP(user.otp_secret, interval=self.OTP_INTERVAL).at(now)
        remaining = self.OTP_INTERVAL - int(now % self.OTP_INTERVAL)
        return code, remaining
