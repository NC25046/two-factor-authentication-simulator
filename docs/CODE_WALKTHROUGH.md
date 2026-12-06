# Understand the code

## The main idea

A password is something you know. An authenticator normally represents something you have: a device holding a secret. Correctly entering the password only starts a pending challenge. The program grants access only after the matching OTP is verified. This app displays the authenticator on screen for learning, so it simulates the second device rather than providing real separation.

## Read the files in this order

1. `auth.py`: start with `User`, `Result` and `Event`, then `AuthService`.
2. `check_password()` and `verify_otp()`: follow one successful login.
3. `_failure()`, `_locked()` and `_clear_session()`: follow the failure paths.
4. `app.py`: see how button callbacks call the service and display results.
5. `tests/test_auth.py`: read a scenario, predict the result, then run it.

## Data and classes

`User` stores a random salt, derived password hash, OTP secret, failed-check count, lockout deadline and last accepted OTP time step. It never retains the original password. The GUI briefly reads a password from an entry field, uses it, then clears the field; this is not a promise of secure memory erasure.

`Result` is a small object with `ok` and `message`. `Event` records the time, username, stage, outcome and explanation. Events deliberately exclude passwords, OTP values and OTP secrets.

`AuthService` owns a dictionary of users and an event list. Its pending user and authenticated user describe the single simulated session. Each registered account has independent failure and replay history.

## Registration and password checks

`register()` validates the username and password length, creates a 16-byte random salt and derives a hash using PBKDF2-HMAC-SHA256 with 600,000 iterations. Each account also gets a random Base32 OTP secret from PyOTP. Two identical passwords produce different stored hashes because their salts differ.

`check_password()` first removes previous session authorization. Unknown accounts fail. Locked accounts are blocked. Otherwise it derives a hash from the supplied password using the stored salt and compares it using `hmac.compare_digest()`. A match sets `pending_user` and a deadline 120 seconds ahead; it does not set `authenticated_user`.

## OTP generation and verification

Conceptually, TOTP uses a secret and a time counter:

```text
time step = floor(Unix timestamp / 30)
code = standardized TOTP calculation(secret, time step)
```

PyOTP performs the cryptographic calculation. The authenticator and verifier agree because they use the same secret and interval. This project uses six digits. A code created near the end of an interval may have only one second left; it is not guaranteed 30 seconds from when you first see it.

`verify_otp()` requires a pending password challenge, checks lockout and challenge expiry, validates six ASCII digits, and asks PyOTP to verify the current interval. `valid_window=0` means adjacent intervals are not accepted.

After a match, the service checks `step <= last_used_step`. If true, that interval was already accepted and the request is rejected. Otherwise it records the step, resets failures, removes the pending challenge and sets the authenticated user. Tracking the time step matters because the library's verification call alone can accept a code repeatedly during its interval.

## Failure handling

`_failure()` increments a per-account counter. Three failed password or OTP checks set a 30-second lockout and remove the pending session. A correct password does not reset the counter: otherwise someone could repeatedly enter a known password to obtain unlimited OTP guesses. Completing both factors resets it. When a lockout expires, `_locked()` resets the failure count so the user can try again.

The clock is injected into `AuthService`. Normally it is `time.time`; tests supply a controlled value. Advancing that value makes expiry tests quick and repeatable without waiting in real time.

## Interface and dashboard

`SimulatorApp` builds widgets and binds buttons to functions. A callback reads input, calls the corresponding service method, clears sensitive entry fields and updates the screen. `refresh()` updates status, enables/disables OTP controls, computes event counts and redraws the log rows. `tick()` updates the simulated code and countdown every quarter second using Tkinter's `after()` scheduling, which avoids blocking the event loop.

CSV export uses Python's `csv` module. Values that begin with spreadsheet formula characters get a leading apostrophe. File-writing errors are shown to the user. Export is manual; logs are not automatically saved.

## Questions you should be able to answer

**Why use PyOTP instead of writing the algorithm?** Reusing an established implementation avoids inventing cryptography and keeps the project focused on application behavior.

**Is hashing encryption?** No. Encryption is reversible with a key. Password verification compares derived hashes; the application does not decrypt the password.

**What is a salt?** Random per-account input to password hashing. It is not a second password and does not need to be secret.

**Is the OTP secret the same as the OTP?** No. The secret is long-lived account material; the six-digit code is derived from it and the current time step.

**Is a correct password a successful login?** No. It only passes the first factor.

**What happens if the code expires?** Verification fails; use the current code while the two-minute challenge remains valid.

**Why store the last time step?** To reject reuse of an already accepted interval.

**Can restarting bypass lockout?** Yes, in this in-memory simulator. Persistent enforcement is future work.

**Why is the phone panel not real 2FA?** Both factors are exposed through the same program. A real deployment needs a separate factor/device and secure enrollment.

**What did you add beyond the library?** The stateful login flow, challenge expiry, failure limit, replay tracking, GUI, logging, export and tests—with AI assistance disclosed.

## Small exercises before presenting

1. Predict what happens when you submit a correct OTP without checking a password. Find both the UI restriction and the service check.
2. Find the three constants controlling lockout attempts, lockout duration and challenge duration.
3. Trace why three incorrect OTPs still cause lockout even if you repeat the password step each time.
4. Explain why the dashboard can show a passed password and a failed login at the same time.
5. Run the replay test and explain each state change in your own words.
