# Prior work, reuse and project contributions

## Established work used here

| Existing work | What it provides | What this project implements around it |
| --- | --- | --- |
| [RFC 6238: TOTP](https://www.rfc-editor.org/rfc/rfc6238) | Standard time-based one-time password design | A visible 30-second countdown and demonstrations of expiry and replay rejection |
| [PyOTP](https://pyauth.github.io/pyotp/) | Generation and verification of standard OTPs | Password-first ordering, tracking the last accepted time step and limiting failures |
| [Python Tkinter](https://docs.python.org/3/library/tkinter.html) | Desktop GUI toolkit | Login/enrollment form, simulated device panel and audit dashboard |
| [Python hashlib](https://docs.python.org/3/library/hashlib.html#key-derivation) | PBKDF2-HMAC password derivation | Random per-account salt and comparison of derived password hashes |
| [Python unittest](https://docs.python.org/3/library/unittest.html) | Automated test framework | Tests of expiry, replay, lockout, state transitions and sensitive-data exclusion |

PyOTP is an external dependency pinned to version 2.9.0 and distributed under the MIT license; its source and license are available in the [PyOTP repository](https://github.com/pyauth/pyotp). It is installed as a dependency rather than copied into this repository. Python and Tkinter retain their upstream licensing. No existing application codebase was forked. The project uses documented library APIs; standard ideas and common programming patterns are not claimed as inventions.

## Contribution relative to a minimal example

A minimal OTP example generates a code and calls a verification function. This simulator adds a complete demonstration flow: account creation, salted password hashing, password-before-OTP enforcement, a short-lived pending challenge, account-level failure counting, temporary lockout, replay protection, a simulated authenticator, event summaries and export. A separate service module makes those rules testable without opening a window.

These are contributions to this implementation, not novel research or claims that other authentication systems lack those features.

## AI-assistance disclosure

This project was developed with OpenAI Codex assistance for implementation, documentation and test preparation. The student should review and run the code, understand the authentication flow and explain the reused libraries and added behavior before presenting it. Do not claim independent authorship of AI-generated code or claim to have performed tests you have not personally run. Record any later student changes accurately.

Suggested wording after studying the project: “I used PyOTP for the established TOTP algorithm and Tkinter for the interface. With AI assistance, I built the demonstration flow, added lockout and replay checks, and connected the activity dashboard. I can explain and demonstrate those parts.”

## Limitations and possible future work

- The on-screen authenticator simulates a second device; it does not prove possession of an independent device.
- State is in memory. Restarting resets lockouts and replay history; a production system must persist them securely and update them atomically.
- This is one local session, not a concurrent multi-user service. It has no HTTPS transport, session cookies or server-side authorization boundary.
- TOTP secrets must be available for verification; unlike passwords, they cannot simply be stored as one-way hashes. Production storage needs appropriate encryption and access controls.
- The simulator distinguishes unknown users and locked accounts through behavior and messages; it does not defend against timing-based account discovery.
- Account lockout can be abused to deny access; production throttling needs a broader design.
- TOTP codes can be phished. This project does not claim phishing resistance.
- Enrollment, recovery codes, secure reset, audit retention, session expiry and real protected resources are outside this assignment implementation.

Useful next steps would be secure persistent storage, real authenticator enrollment and dedicated recovery flows, followed by a security review before real use.
