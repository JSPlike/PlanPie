"""회원가입 전 이메일 인증

인증번호 발송 → 확인 → 서명된 가입 토큰 발급 → 회원가입 시 토큰 검증
"""
import secrets
from datetime import timedelta

from django.conf import settings
from django.core import signing
from django.core.mail import send_mail
from django.db import transaction
from django.utils import timezone
from django.utils.crypto import constant_time_compare, salted_hmac

from .models import SignupEmailCode

CODE_TTL = timedelta(minutes=10)
RESEND_COOLDOWN = timedelta(seconds=60)
MAX_ATTEMPTS = 5
SIGNUP_TOKEN_MAX_AGE = 60 * 30  # 인증 후 30분 안에 가입 완료
SIGNUP_TOKEN_SALT = 'accounts.signup-email'


class ResendTooSoon(Exception):
    pass


def _hash_code(email, code):
    return salted_hmac('accounts.signup-code', f'{email}:{code}', algorithm='sha256').hexdigest()


@transaction.atomic
def send_code(email):
    """인증번호를 새로 만들어 발송한다. 발송에 실패하면 롤백되어 바로 재시도할 수 있다."""
    now = timezone.now()
    record = SignupEmailCode.objects.select_for_update().filter(email=email).first()
    if record and now - record.sent_at < RESEND_COOLDOWN:
        raise ResendTooSoon()

    code = f'{secrets.randbelow(10 ** 6):06d}'
    SignupEmailCode.objects.update_or_create(email=email, defaults={
        'code_hash': _hash_code(email, code),
        'attempts': 0,
        'sent_at': now,
        'expires_at': now + CODE_TTL,
    })
    send_mail(
        subject='[PlanPie] 회원가입 인증번호',
        message=(
            f'PlanPie 회원가입 인증번호는 {code} 입니다.\n\n'
            '10분 안에 가입 화면에 입력해주세요.\n'
            '회원가입을 요청하지 않으셨다면 이 메일을 무시하셔도 됩니다.'
        ),
        from_email=settings.DEFAULT_FROM_EMAIL,
        recipient_list=[email],
    )


@transaction.atomic
def verify_code(email, code):
    """인증번호가 맞으면 가입 토큰을, 틀리거나 만료됐으면 None을 반환한다."""
    record = SignupEmailCode.objects.select_for_update().filter(email=email).first()
    if not record or record.expires_at < timezone.now() or record.attempts >= MAX_ATTEMPTS:
        return None

    if not constant_time_compare(record.code_hash, _hash_code(email, code)):
        record.attempts += 1
        record.save(update_fields=['attempts'])
        return None

    record.delete()
    return signing.dumps(email, salt=SIGNUP_TOKEN_SALT)


def is_valid_signup_token(token, email):
    try:
        return signing.loads(token, salt=SIGNUP_TOKEN_SALT, max_age=SIGNUP_TOKEN_MAX_AGE) == email
    except signing.BadSignature:
        return False
