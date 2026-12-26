import re
from datetime import timedelta
from smtplib import SMTPException
from unittest.mock import patch

from django.core import mail, signing
from django.utils import timezone
from rest_framework.test import APITestCase
from rest_framework_simplejwt.tokens import RefreshToken

from .models import EmailVerificationToken, SignupEmailCode, SocialAccount, User

EMAIL = 'user@example.com'
PASSWORD = 'planpie-pass-1'


class EmailVerificationLoginTests(APITestCase):
    def create_user(self, **kwargs):
        return User.objects.create_user(email=EMAIL, password=PASSWORD, **kwargs)

    def login(self, password=PASSWORD):
        return self.client.post('/api/accounts/login/', {'email': EMAIL, 'password': password})

    def test_existing_unverified_user_can_login_after_email_link(self):
        self.create_user()
        res = self.login()
        self.assertEqual(res.status_code, 403)
        self.assertEqual(res.data['code'], 'email_not_verified')

        self.client.post('/api/accounts/resend-verification/', {'email': EMAIL})
        token = EmailVerificationToken.objects.get(is_used=False).token
        res = self.client.post('/api/accounts/verify-email/', {'token': token})
        self.assertEqual(res.status_code, 200)
        self.assertEqual(self.login().status_code, 200)

    def test_wrong_password_does_not_reveal_verification_state(self):
        self.create_user()
        res = self.login('wrong-password')
        self.assertEqual(res.status_code, 400)
        self.assertNotIn('code', res.data)

    def test_token_endpoints_reject_unverified_user(self):
        user = self.create_user()
        res = self.client.post('/api/token/', {'email': EMAIL, 'password': PASSWORD})
        self.assertEqual(res.status_code, 401)
        res = self.client.post('/api/accounts/token/refresh/', {'refresh': str(RefreshToken.for_user(user))})
        self.assertEqual(res.status_code, 401)

    def test_profile_update_cannot_change_email_or_verification(self):
        user = self.create_user()
        self.client.force_authenticate(user)
        res = self.client.patch('/api/accounts/user/', {'is_verified': True, 'email': 'other@example.com'})
        self.assertEqual(res.status_code, 200)
        user.refresh_from_db()
        self.assertFalse(user.is_verified)
        self.assertEqual(user.email, EMAIL)

    def social_login(self, is_verified):
        info = {'social_id': '1', 'email': EMAIL, 'is_verified': is_verified}
        with patch('accounts.serializers.SocialLoginSerializer.validate_kakao_token', return_value=info):
            return self.client.post('/api/accounts/social-login/', {'provider': 'kakao', 'access_token': 'x'})

    def test_social_login_with_verified_email_verifies_account(self):
        user = self.create_user()
        self.assertEqual(self.social_login(True).status_code, 200)
        user.refresh_from_db()
        self.assertTrue(user.is_verified)
        self.assertFalse(user.has_usable_password())

    def test_social_login_with_unverified_email_is_rejected_and_not_linked(self):
        self.create_user()
        self.assertEqual(self.social_login(False).status_code, 403)
        self.assertFalse(SocialAccount.objects.exists())


class SignupEmailCodeTests(APITestCase):
    def send_code(self, email=EMAIL):
        return self.client.post('/api/accounts/register/send-code/', {'email': email})

    def verify(self, code):
        return self.client.post('/api/accounts/register/verify-code/', {'email': EMAIL, 'code': code})

    def register(self, token, email=EMAIL):
        data = {'email': email, 'username': 'tester', 'password': PASSWORD, 'password2': PASSWORD}
        if token is not None:
            data['verification_token'] = token
        return self.client.post('/api/accounts/register/', data)

    def mailed_code(self):
        return re.search(r'\d{6}', mail.outbox[-1].body).group()

    def get_token(self):
        self.assertEqual(self.send_code().status_code, 200)
        return self.verify(self.mailed_code()).data['verification_token']

    def test_signup_creates_verified_logged_in_user(self):
        res = self.register(self.get_token())
        self.assertEqual(res.status_code, 201)
        self.assertIn('access', res.data)
        self.assertTrue(User.objects.get(email=EMAIL).is_verified)
        res = self.client.post('/api/accounts/login/', {'email': EMAIL, 'password': PASSWORD})
        self.assertEqual(res.status_code, 200)

    def test_register_requires_token_for_same_email(self):
        token = self.get_token()
        self.assertEqual(self.register(None).status_code, 400)
        self.assertEqual(self.register('forged').status_code, 400)
        self.assertEqual(self.register(token, email='other@example.com').status_code, 400)
        self.assertFalse(User.objects.exists())

    def test_expired_token_is_rejected(self):
        token = self.get_token()
        with patch('django.core.signing.time.time', return_value=signing.time.time() + 31 * 60):
            self.assertEqual(self.register(token).status_code, 400)

    def test_code_is_locked_after_five_failures(self):
        self.send_code()
        code = self.mailed_code()
        wrong = '000000' if code != '000000' else '111111'
        for _ in range(5):
            self.assertEqual(self.verify(wrong).status_code, 400)
        self.assertEqual(self.verify(code).status_code, 400)

    def test_expired_code_is_rejected(self):
        self.send_code()
        SignupEmailCode.objects.update(expires_at=timezone.now() - timedelta(seconds=1))
        self.assertEqual(self.verify(self.mailed_code()).status_code, 400)

    def test_resend_cooldown_and_existing_email(self):
        self.assertEqual(self.send_code().status_code, 200)
        self.assertEqual(self.send_code().status_code, 429)
        User.objects.create_user(email='taken@example.com', password=PASSWORD)
        self.assertEqual(self.send_code('taken@example.com').status_code, 400)

    def test_mail_failure_allows_immediate_retry(self):
        with patch('accounts.signup.send_mail', side_effect=SMTPException), self.assertLogs('accounts.views', 'ERROR'):
            self.assertEqual(self.send_code().status_code, 503)
        self.assertEqual(self.send_code().status_code, 200)
