# Verification guide

## Local verification recorded on 6 December 2026

All 16 automated tests passed on Windows with Python 3.14 and PyOTP 2.9.0. A separate interface smoke check constructed the Tkinter app and exercised registration, password approval, OTP success, input clearing, logout, disabled OTP controls and CSV export through its callbacks. The CSV contained the expected header and three event rows. This does not replace a visual usability review or testing on other operating systems.

## Automated tests

Run `python -m unittest discover -s tests -v` in an environment with `requirements.txt` installed. The test suite covers:

- Password approval without premature access.
- OTP submission without a password challenge.
- Unknown accounts and incorrect passwords.
- Code expiry at the next interval.
- Reuse rejection and acceptance of a fresh interval.
- Lockout before its deadline and release at the deadline.
- Resistance to resetting OTP failures by repeating the password step.
- Two-minute challenge expiry.
- Malformed and non-ASCII OTP input.
- Cancellation and removal of previous access when restarting login.
- Distinct salts, hashes and OTP secrets for different accounts.
- Registration validation and independent account lockout.
- Exclusion of credentials from log contents.
- One published RFC 6238 reference vector through PyOTP.

The GitHub Actions configuration runs these service tests on Python 3.11–3.14. A workflow file is not evidence of a successful remote run; check the repository's Actions page after publishing.

## Manual interface checklist

1. Create an account, re-enter the password, verify the displayed code and confirm access.
2. Confirm password and OTP fields clear after submission.
3. Cancel a pending challenge and confirm OTP verification is disabled.
4. Confirm the countdown updates without freezing the interface.
5. Switch between two practice accounts in the authenticator selector.
6. Export a CSV, open it and compare its rows with the dashboard.
7. Cancel the export dialog and verify the app continues normally.
8. Resize the window and check the form and activity table remain usable.
9. Close and reopen; verify that accounts and logs have reset.

These checks are instructions for reproducing verification, not a claim that every manual step has been performed on every operating system.
