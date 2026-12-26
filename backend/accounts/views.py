import logging
from smtplib import SMTPException

from rest_framework import status, generics
from rest_framework.views import APIView
from rest_framework.decorators import action
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework_simplejwt.tokens import RefreshToken
from django.db import transaction
from django.shortcuts import get_object_or_404
from django.utils import timezone
from django.core.mail import send_mail
from django.template.loader import render_to_string
from django.utils.html import strip_tags
from django.conf import settings
from datetime import timedelta
from . import signup
from .authentication import EmailNotVerified
from .models import User, SocialAccount, EmailVerificationToken
from .serializers import (
    UserSerializer, 
    RegisterSerializer, 
    SignupEmailSerializer,
    SignupCodeSerializer,
    LoginSerializer, 
    SocialLoginSerializer,
    UpdateProfileSerializer,
    ChangePasswordSerializer,
)

logger = logging.getLogger(__name__)


class SignupEmailCodeView(APIView):
    """회원가입 1단계: 이메일로 인증번호 발송"""
    permission_classes = [AllowAny]
    
    def post(self, request):
        serializer = SignupEmailSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        
        try:
            signup.send_code(serializer.validated_data['email'])
        except signup.ResendTooSoon:
            return Response(
                {'email': ['인증번호는 1분에 한 번만 받을 수 있습니다. 잠시 후 다시 시도해주세요.']},
                status=status.HTTP_429_TOO_MANY_REQUESTS
            )
        except (SMTPException, OSError):
            logger.exception('가입 인증번호 메일 발송 실패')
            return Response(
                {'email': ['인증 메일을 보내지 못했습니다. 잠시 후 다시 시도해주세요.']},
                status=status.HTTP_503_SERVICE_UNAVAILABLE
            )
        
        return Response({'message': '인증번호를 발송했습니다. 메일함을 확인해주세요.'})


class SignupEmailVerifyView(APIView):
    """회원가입 2단계: 인증번호 확인 후 가입 토큰 발급"""
    permission_classes = [AllowAny]
    
    def post(self, request):
        serializer = SignupCodeSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        
        token = signup.verify_code(**serializer.validated_data)
        if not token:
            return Response(
                {'code': ['인증번호가 올바르지 않거나 만료되었습니다. 계속 실패하면 인증번호를 다시 받아주세요.']},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        return Response({'verification_token': token})


class RegisterView(APIView):
    """회원가입 3단계: 이메일 인증을 마친 사용자 생성"""
    permission_classes = [AllowAny]
    
    @transaction.atomic
    def post(self, request):
        serializer = RegisterSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.save()
        
        # JWT 토큰 생성
        refresh = RefreshToken.for_user(user)
        
        return Response({
            'user': UserSerializer(user).data,
            'access': str(refresh.access_token),
            'refresh': str(refresh),
            'message': '회원가입이 완료되었습니다.',
        }, status=status.HTTP_201_CREATED)


class LoginView(APIView):
    """로그인"""
    permission_classes = [AllowAny]
    
    def post(self, request):
        serializer = LoginSerializer(data=request.data, context={'request': request})
        serializer.is_valid(raise_exception=True)
        user = serializer.validated_data['user']
        
        # 이메일 인증을 완료한 사용자만 로그인 가능
        if not user.is_verified:
            raise EmailNotVerified()
        
        # 마지막 로그인 시간 업데이트
        user.update_last_login()
        
        # JWT 토큰 생성
        refresh = RefreshToken.for_user(user)
        
        return Response({
            'user': UserSerializer(user).data,
            'access': str(refresh.access_token),
            'refresh': str(refresh),
        })


class SocialLoginView(APIView):
    """소셜 로그인"""
    permission_classes = [AllowAny]
    
    @transaction.atomic
    def post(self, request):
        serializer = SocialLoginSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        
        provider = serializer.validated_data['provider']
        social_id = serializer.validated_data['social_id']
        user_info = serializer.validated_data['user_info']
        access_token = serializer.validated_data.get('access_token')
        
        # 소셜 계정으로 사용자 찾기 또는 생성
        user = self._get_or_create_user(provider, social_id, user_info, access_token)
        
        if not user.is_verified:
            self._verify_by_provider(user, user_info)
        
        # 마지막 로그인 시간 업데이트
        user.update_last_login()
        
        # JWT 토큰 생성
        refresh = RefreshToken.for_user(user)
        
        return Response({
            'user': UserSerializer(user).data,
            'access': str(refresh.access_token),
            'refresh': str(refresh),
        })
    
    def _verify_by_provider(self, user, user_info):
        """소셜 제공자가 같은 이메일을 인증했다면 이메일 인증을 완료 처리"""
        if not (user_info.get('is_verified') and user_info.get('email') == user.email):
            # 예외로 트랜잭션이 롤백되어 소셜 계정 연결도 남지 않는다
            raise EmailNotVerified()
        
        user.is_verified = True
        # 인증 전에 설정된 비밀번호는 이메일 소유자가 만든 것인지 알 수 없으므로
        # 무효화한다 (타인이 미리 가입해 둔 계정으로 접근하는 것을 방지)
        user.set_unusable_password()
        user.save(update_fields=['is_verified', 'password'])
    
    def _get_or_create_user(self, provider, social_id, user_info, access_token):
        """소셜 계정으로 사용자 찾기 또는 생성"""
        # 기존 소셜 계정 확인
        social_account = SocialAccount.objects.filter(
            provider=provider,
            social_id=social_id
        ).first()
        
        if social_account:
            # 기존 사용자 반환 및 토큰 업데이트
            if access_token:
                social_account.access_token = access_token
                social_account.save(update_fields=['access_token'])
            return social_account.user
        
        # 이메일로 기존 사용자 확인
        email = user_info.get('email')
        if email:
            user = User.objects.filter(email=email).first()
            if user:
                # 기존 사용자에 소셜 계정 연결
                SocialAccount.objects.create(
                    user=user,
                    provider=provider,
                    social_id=social_id,
                    access_token=access_token,
                    extra_data=user_info
                )
                return user
        
        # 새 사용자 생성
        user = User.objects.create(
            email=email or f"{social_id}@{provider}.social",
            username=user_info.get('username', social_id),
            first_name=user_info.get('first_name', ''),
            last_name=user_info.get('last_name', ''),
            profile_image_url=user_info.get('profile_image_url', ''),
            login_method=provider,
            is_verified=True,  # 소셜 로그인은 이미 검증됨
        )
        user.set_unusable_password()  # 소셜 로그인 사용자는 비밀번호 없음
        user.save()
        
        # 소셜 계정 생성
        SocialAccount.objects.create(
            user=user,
            provider=provider,
            social_id=social_id,
            access_token=access_token,
            extra_data=user_info
        )
        
        return user

class UserView(APIView):
    permission_classes = [IsAuthenticated]
    
    def get(self, request):
        """현재 로그인한 사용자 정보 조회"""
        serializer = UserSerializer(request.user)
        return Response(serializer.data)
    
    def patch(self, request):
        """사용자 정보 업데이트"""
        serializer = UserSerializer(
            request.user, 
            data=request.data, 
            partial=True
        )
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    
    def delete(self, request):
        """계정 삭제"""
        user = request.user
        # 삭제 전 확인 (옵션)
        password = request.data.get('password')
        if user.has_usable_password() and not user.check_password(password):
            return Response(
                {'error': '비밀번호가 일치하지 않습니다.'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        user.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)

class PasswordChangeView(APIView):
    """비밀번호 변경"""
    permission_classes = [IsAuthenticated]
    
    def post(self, request):
        serializer = ChangePasswordSerializer(
            data=request.data,
            context={'request': request}
        )
        serializer.is_valid(raise_exception=True)
        
        user = request.user
        user.set_password(serializer.validated_data['new_password'])
        user.save()
        
        # 새 토큰 발급 (선택사항)
        refresh = RefreshToken.for_user(user)
        
        return Response({
            'message': '비밀번호가 변경되었습니다.',
            'access': str(refresh.access_token),
            'refresh': str(refresh),
        })


class SocialAccountView(APIView):
    """소셜 계정 관리"""
    permission_classes = [IsAuthenticated]
    
    def get(self, request):
        """연결된 소셜 계정 목록"""
        social_accounts = SocialAccount.objects.filter(user=request.user)
        data = [
            {
                'provider': sa.provider,
                'connected_at': sa.created_at,
                'email': sa.extra_data.get('email', '')
            }
            for sa in social_accounts
        ]
        return Response(data)
    
    def delete(self, request):
        """소셜 계정 연결 해제"""
        provider = request.data.get('provider')
        
        if not provider:
            return Response(
                {'error': 'provider를 지정해주세요.'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # 소셜 계정 찾기
        social_account = get_object_or_404(
            SocialAccount,
            user=request.user,
            provider=provider
        )
        
        # 마지막 로그인 방법인지 확인
        if not request.user.has_usable_password() and \
           SocialAccount.objects.filter(user=request.user).count() == 1:
            return Response(
                {'error': '마지막 로그인 방법은 해제할 수 없습니다. 먼저 비밀번호를 설정해주세요.'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        social_account.delete()
        return Response({'message': f'{provider} 계정 연결이 해제되었습니다.'})


class LogoutView(APIView):
    """로그아웃"""
    permission_classes = [IsAuthenticated]
    
    def post(self, request):
        try:
            # Refresh 토큰 블랙리스트 추가 (선택사항)
            refresh_token = request.data.get('refresh')
            if refresh_token:
                token = RefreshToken(refresh_token)
                token.blacklist()
            
            return Response({'message': '로그아웃되었습니다.'})
        except Exception as e:
            # 블랙리스트 실패해도 로그아웃은 성공으로 처리
            return Response({'message': '로그아웃되었습니다.'})


class EmailCheckView(APIView):
    """이메일 중복 확인"""
    permission_classes = [AllowAny]
    
    def post(self, request):
        email = request.data.get('email')
        
        if not email:
            return Response(
                {'error': 'email을 입력해주세요.'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        exists = User.objects.filter(email=email).exists()
        return Response({
            'email': email,
            'available': not exists,
            'message': '사용 가능한 이메일입니다.' if not exists else '이미 사용 중인 이메일입니다.'
        })


class EmailVerificationView(APIView):
    """이메일 인증"""
    permission_classes = [AllowAny]
    
    def post(self, request):
        token = request.data.get('token')
        
        if not token:
            return Response(
                {'error': '인증 토큰이 필요합니다.'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        try:
            verification_token = EmailVerificationToken.objects.get(
                token=token,
                is_used=False
            )
        except EmailVerificationToken.DoesNotExist:
            return Response(
                {'error': '유효하지 않거나 만료된 인증 토큰입니다.'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # 토큰 만료 확인
        if verification_token.is_expired():
            return Response(
                {'error': '인증 토큰이 만료되었습니다. 재발송을 요청해주세요.'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # 사용자 인증 완료 처리
        user = verification_token.user
        user.is_verified = True
        user.save(update_fields=['is_verified'])
        
        # 토큰 사용 처리
        verification_token.is_used = True
        verification_token.save(update_fields=['is_used'])
        
        return Response({
            'message': '이메일 인증이 완료되었습니다.',
            'user': UserSerializer(user).data
        })


class ResendVerificationEmailView(APIView):
    """이메일 인증 재발송"""
    permission_classes = [AllowAny]
    
    def post(self, request):
        email = request.data.get('email')
        
        if not email:
            return Response(
                {'error': '이메일을 입력해주세요.'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        try:
            user = User.objects.get(email=email)
        except User.DoesNotExist:
            # 보안을 위해 존재하지 않는 이메일이어도 성공 메시지 반환
            return Response({
                'message': '이메일이 발송되었습니다. 받지 못하셨다면 스팸함을 확인해주세요.'
            })
        
        # 이미 인증된 사용자
        if user.is_verified:
            return Response({
                'message': '이미 인증이 완료된 이메일입니다.'
            })
        
        # 인증 이메일 재발송
        self._send_verification_email(user)
        
        return Response({
            'message': '인증 이메일이 재발송되었습니다. 받지 못하셨다면 스팸함을 확인해주세요.'
        })
    
    def _send_verification_email(self, user):
        """이메일 인증 메일 발송"""
        # 기존 미사용 토큰 비활성화
        EmailVerificationToken.objects.filter(
            user=user,
            is_used=False
        ).update(is_used=True)
        
        # 새 토큰 생성
        token = EmailVerificationToken.generate_token()
        expires_at = timezone.now() + timedelta(days=1)  # 24시간 유효
        
        verification_token = EmailVerificationToken.objects.create(
            user=user,
            token=token,
            expires_at=expires_at
        )
        
        # 이메일 발송
        verification_url = f"{settings.FRONTEND_URL}/verify-email?token={token}"
        
        subject = '[PlanPie] 이메일 인증을 완료해주세요'
        
        context = {
            'user': user,
            'verification_url': verification_url,
            'token': token,
        }
        
        # HTML 이메일 템플릿 사용 (템플릿이 없으면 간단한 텍스트)
        try:
            html_message = render_to_string('accounts/verification_email.html', context)
            plain_message = strip_tags(html_message)
        except:
            # 템플릿이 없으면 간단한 텍스트 메시지
            plain_message = f"""
안녕하세요 {user.get_full_name() or user.username}님,

PlanPie 이메일 인증을 완료해주세요.

아래 링크를 클릭하여 이메일 인증을 완료해주세요:
{verification_url}

이 링크는 24시간 동안 유효합니다.

감사합니다.
PlanPie 팀
            """
            html_message = None
        
        send_mail(
            subject=subject,
            message=plain_message,
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=[user.email],
            html_message=html_message,
            fail_silently=False,
        )