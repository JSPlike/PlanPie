  // 사용자 모델
  export interface User {
    id: string;
    email: string | null;
    username: string;
    first_name: string;
    last_name: string;
    phone_number?: string;
    profile_image?: string;
    profile_image_url?: string;
    birth_date?: string;
    birth_date_public?: boolean;
    status_message?: string;
    login_method: 'email' | 'google' | 'kakao';
    is_active: boolean;
    is_staff: boolean;
    is_verified: boolean;
    date_joined: string;
    last_login?: string;
  }
  
  // 인증 토큰
  export interface AuthTokens {
    access: string;
    refresh: string;
  }
  
  // 회원가입 요청
  export interface RegisterRequest {
    email: string;
    username: string;
    password: string;
    password2: string;
    verification_token: string; // 이메일 인증번호 확인 후 발급되는 가입 토큰
    first_name?: string;
    last_name?: string;
  }
  
  // 로그인 요청
  export interface LoginRequest {
    email: string;
    password: string;
  }
  
  // 소셜 로그인 요청
  export interface SocialLoginRequest {
    provider: 'google' | 'kakao';
    access_token: string;
  }
  
  // API 응답
  export interface AuthResponse {
    user: User;
    access: string;  // 직접 access
    refresh: string; // 직접 refresh
    message?: string; // 선택적 메시지 (회원가입 시 이메일 인증 안내 등)
  }
  
  // 에러 응답
  export interface ErrorResponse {
    detail?: string;
    [key: string]: any;
  }
  