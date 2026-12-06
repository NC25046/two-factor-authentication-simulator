# Five-minute presentation guide

Use these notes after running and understanding the code. Replace general statements with your own observations; do not claim work or testing you did not perform.

## 0:00–0:40 — Problem and purpose

“My project demonstrates two-factor authentication. If someone learns a password, the password alone should not complete a login. This simulator adds a time-based code and shows each authentication check on a dashboard.”

## 0:40–1:20 — Existing work and contribution

“TOTP is an existing standard. I used PyOTP for its generation and verification and Tkinter for the interface. With AI assistance, this implementation adds the password-first flow, expiry, code-reuse checks, temporary lockout and the activity dashboard. I am not claiming to have invented 2FA or the OTP algorithm.”

## 1:20–2:20 — Successful login

Create a practice account and explain that the password field clears. Re-enter its password and check it. Point out that the application still has not granted access. Read the current code from the simulated authenticator, type it, and verify. Show the success row and access-granted state.

## 2:20–3:20 — Failure scenarios

Log out and repeat the password step. Before the code changes, reuse the accepted code to show replay rejection. If the interval changes too quickly, explain what happened and repeat with a fresh successful code.

Then enter incorrect codes until the account locks. Show the failure rows and lockout message. Explain that the counter combines incorrect password and OTP checks, and that repeating a correct password does not reset it.

## 3:20–4:10 — Explain the code

Open `auth.py`. Explain `pending_user` versus `authenticated_user`, show `totp.verify()`, and point to `last_used_step`. Show a test that advances the clock to prove expiry without sleeping. Mention that the GUI and authentication rules are separated to make testing easier.

## 4:10–5:00 — Limitations and conclusion

“The authenticator is deliberately visible for teaching. A real system would use a separate device and secure enrollment. This program keeps state only in memory, so it resets on exit. Future work would add secure persistence and real enrollment. My main learning outcome is understanding how both factors and the failure rules fit together.”

## Before class

- Install dependencies and open the application before you present.
- Run all tests and read any failures.
- Practise the demo with made-up credentials.
- Keep `auth.py` and the walkthrough ready.
- Be prepared to disclose AI assistance and explain any function the teacher selects.
- Add your own name/student number only if required; none has been inferred from the class lists.
