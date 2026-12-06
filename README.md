# Two-Factor Authentication Simulator

A Python desktop project demonstrating why a password alone is not enough to complete a two-factor login. Built with **Tkinter** and **PyOTP** for the “Two-Factor Authentication Simulator” assignment (project 13 in the topic list).

## Run it

Install Python 3.11 or later with Tkinter (included in the usual Windows Python installer). In this folder:

```powershell
python -m venv .venv
.venv\Scripts\python -m pip install -r requirements.txt
.venv\Scripts\python app.py
```

On macOS/Linux, use `.venv/bin/python` instead. Some Linux distributions require their `python3-tk` package. Internet access is needed to install PyOTP; the simulator itself works offline. GitHub stores the source; GitHub Pages cannot run this Python desktop app.

## Try it

1. Keep the username `student`, enter a made-up password of at least eight characters, and click **Create account**.
2. Re-enter that password and click **1. Check password**. The password field clears after each operation.
3. Read the six-digit code in the simulated authenticator panel. Enter it without the visual space and click **2. Verify code**.
4. Observe **Access granted** and the authentication activity table.
5. Log out, repeat the password step, and try reusing that code before it changes. It is rejected.
6. Try three incorrect checks to trigger a 30-second account lockout. Then retry after the wait.

Use only practice credentials. The authenticator panel intentionally exposes a simulated device's code for teaching. It is not an independent possession factor while displayed in the same program. No email or SMS is sent.

## Assignment coverage

| Requested feature | Implementation |
| --- | --- |
| Username/password login form | Tkinter entries; salted password-hash verification |
| OTP generation and verification | PyOTP TOTP, six digits, 30-second intervals |
| Status messages and error logging | Clear result messages and structured in-memory events |
| Dashboard of authentication attempts | Activity table and counts of passed, failed, blocked and successful checks |
| Suggested Python libraries | Tkinter and PyOTP |

Additional features: one-use code enforcement, three-failure lockout, two-minute login challenge, independent accounts, countdown, CSV export, automated tests and a presentation guide. Dashboard counts represent individual factor checks, not unique complete login attempts.

## What existed before / what this project adds

TOTP and 2FA are established ideas. **PyOTP implements the OTP algorithm**; this project does not claim to invent cryptography. **Tkinter supplies the GUI framework**, while Python's `hashlib` supplies PBKDF2 password hashing. The project combines them into a teaching application and implements the state transitions, lockout, replay checks, audit events, dashboard, exports and tests.

See [prior work and attribution](docs/PRIOR_WORK.md) for sources, a comparison and an accurate AI-assistance disclosure. No external application repository was copied or forked to produce this project.

## Understand and present it

- [Code walkthrough and viva questions](docs/CODE_WALKTHROUGH.md)
- [Five-minute demonstration and presentation notes](docs/PRESENTATION.md)
- [Prior work, contributions and limitations](docs/PRIOR_WORK.md)
- [Test cases and manual checks](docs/TESTING.md)

## Project structure

```text
app.py                      Tkinter interface, countdown and CSV export
auth.py                     Account model and authentication rules
tests/test_auth.py          Automated behavior tests
requirements.txt           Pinned third-party dependency
.github/workflows/tests.yml GitHub Actions test configuration
docs/                       Explanation, attribution and demonstration notes
```

Run tests:

```powershell
.venv\Scripts\python -m unittest discover -s tests -v
```

## Scope

This is a single-process educational simulator, not a production authentication service. Accounts, secrets, lockout state, accepted OTP counters and logs stay in memory and disappear on exit. Restarting resets protections. It has no network server, real device enrollment, database, recovery flow or protected resource. Code acceptance uses the current 30-second interval only; there is no clock-skew allowance. An incorrect code and an expired code have the same error because the verifier cannot distinguish them reliably. The password length rule is a demonstration rule, not a claim of complete password-policy compliance.

See the limitations document before describing it as secure or deploying any derivative.
