from rest_framework.exceptions import PermissionDenied
from rest_framework_simplejwt.authentication import default_user_authentication_rule


class EmailNotVerified(PermissionDenied):
    """이메일 인증 전 로그인 시도 (프론트엔드는 code로 구분한다)

    401은 웹 클라이언트의 토큰 갱신 인터셉터가 가로채므로 403을 사용한다.
    """
    def __init__(self):
        super().__init__({
            'detail': '이메일 인증이 필요합니다. 메일함에서 인증을 완료한 후 로그인해주세요.',
            'code': 'email_not_verified',
        })


def verified_user_authentication_rule(user):
    """JWT 발급/갱신 허용 조건: 활성 사용자이면서 이메일 인증 완료 (SIMPLE_JWT에서 사용)"""
    return default_user_authentication_rule(user) and user.is_verified
