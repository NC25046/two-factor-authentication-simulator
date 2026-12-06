import unittest

import pyotp

from auth import AuthService


class AuthenticationTests(unittest.TestCase):
    def setUp(self):
        self.now = 1_800_000_000
        self.auth = AuthService(clock=lambda: self.now)
        self.auth.register("student", "PracticePass123!")

    def password(self):
        return self.auth.check_password("student", "PracticePass123!")

    def code(self):
        return self.auth.simulator_code("student")[0]

    def wrong_code(self):
        return "000000" if self.code() != "000000" else "111111"

    def test_password_alone_does_not_grant_access(self):
        self.assertTrue(self.password().ok)
        self.assertIsNone(self.auth.authenticated_user)
        self.assertTrue(self.auth.verify_otp(self.code()).ok)
        self.assertEqual(self.auth.authenticated_user, "student")

    def test_otp_requires_password(self):
        self.assertFalse(self.auth.verify_otp(self.code()).ok)
        self.assertIsNone(self.auth.authenticated_user)

    def test_unknown_user_and_wrong_password(self):
        self.assertFalse(self.auth.check_password("missing", "anything").ok)
        self.assertFalse(self.auth.check_password("student", "wrong").ok)
        self.assertIsNone(self.auth.pending_user)

    def test_old_code_expires_at_next_interval(self):
        self.password()
        previous_code = self.code()
        self.now += 30
        self.assertNotEqual(previous_code, self.code())
        self.assertFalse(self.auth.verify_otp(previous_code).ok)

    def test_code_replay_rejected_and_next_code_accepted(self):
        self.password()
        code = self.code()
        self.assertTrue(self.auth.verify_otp(code).ok)
        self.auth.logout()
        self.password()
        self.assertIn("already used", self.auth.verify_otp(code).message)
        self.now += 30
        self.assertTrue(self.auth.verify_otp(self.code()).ok)

    def test_password_lockout_and_release(self):
        for _ in range(3):
            self.auth.check_password("student", "wrong")
        self.assertFalse(self.password().ok)
        self.now += 29
        self.assertFalse(self.password().ok)
        self.now += 1
        self.assertTrue(self.password().ok)

    def test_restarting_password_step_cannot_reset_otp_failures(self):
        for _ in range(3):
            self.assertTrue(self.password().ok)
            self.assertFalse(self.auth.verify_otp(self.wrong_code()).ok)
        self.assertFalse(self.password().ok)
        self.assertIsNone(self.auth.pending_user)

    def test_challenge_expiry(self):
        self.password()
        self.now += 120
        self.assertIn("expired", self.auth.verify_otp(self.code()).message)
        self.assertIsNone(self.auth.pending_user)

    def test_malformed_code_counts_as_failure(self):
        self.password()
        for code in ("abc123", "12345", "١٢٣٤٥٦"):
            self.assertFalse(self.auth.verify_otp(code).ok)
        self.assertFalse(self.password().ok)

    def test_logout_cancels_pending_challenge(self):
        self.password()
        self.auth.logout()
        self.assertFalse(self.auth.verify_otp(self.code()).ok)

    def test_starting_new_login_removes_previous_access(self):
        self.password()
        self.auth.verify_otp(self.code())
        self.auth.check_password("missing", "wrong")
        self.assertIsNone(self.auth.authenticated_user)

    def test_accounts_have_distinct_secrets_and_salted_hashes(self):
        self.auth.register("other", "PracticePass123!")
        first, second = self.auth.users.values()
        self.assertNotEqual(first.salt, second.salt)
        self.assertNotEqual(first.password_hash, second.password_hash)
        self.assertNotEqual(first.otp_secret, second.otp_secret)
        self.assertFalse(hasattr(first, "password"))

    def test_registration_validation(self):
        self.assertFalse(self.auth.register("student", "AnotherPassword").ok)
        self.assertFalse(self.auth.register("=formula", "AnotherPassword").ok)
        self.assertFalse(self.auth.register("valid", "short").ok)

    def test_logs_do_not_contain_credentials(self):
        self.password()
        code = self.code()
        self.auth.verify_otp(code)
        logs = repr(self.auth.events)
        for sensitive in ("PracticePass123!", code, self.auth.users["student"].otp_secret):
            self.assertNotIn(sensitive, logs)

    def test_account_lockout_is_independent(self):
        self.auth.register("other", "OtherPassword")
        for _ in range(3):
            self.auth.check_password("student", "wrong")
        self.assertTrue(self.auth.check_password("other", "OtherPassword").ok)

    def test_rfc_6238_reference_vector(self):
        # RFC 6238 Appendix B: SHA-1, 8 digits, timestamp 59 -> 94287082.
        secret = "GEZDGNBVGY3TQOJQGEZDGNBVGY3TQOJQ"
        self.assertEqual(pyotp.TOTP(secret, digits=8).at(59), "94287082")


if __name__ == "__main__":
    unittest.main()
