# 구글 로그인 설정 가이드

## 1. 구글 클라우드 콘솔 설정

### 1.1 프로젝트 생성
1. [Google Cloud Console](https://console.cloud.google.com/) 접속
2. 프로젝트 선택 또는 새 프로젝트 생성
3. 프로젝트 이름: PlanPie (또는 원하는 이름)

### 1.2 OAuth 2.0 클라이언트 ID 생성
1. **API 및 서비스** → **사용자 인증 정보** 이동
2. **사용자 인증 정보 만들기** → **OAuth 클라이언트 ID** 선택
3. **동의 화면 구성** (처음 설정 시)
   - 사용자 유형: 외부 선택
   - 앱 이름: PlanPie
   - 사용자 지원 이메일: 본인 이메일
   - 개발자 연락처 정보: 본인 이메일
   - 저장 후 계속

4. **OAuth 클라이언트 ID 만들기**
   - 애플리케이션 유형: **웹 애플리케이션**
   - 이름: PlanPie Web Client
   - 승인된 JavaScript 원본:
     - `http://localhost:3000` (개발 환경)
     - `https://planpie.com` (프로덕션 환경)
   - 승인된 리디렉션 URI:
     - `http://localhost:3000` (개발 환경)
     - `https://planpie.com` (프로덕션 환경)
   - 만들기 클릭

5. **클라이언트 ID 복사**
   - 생성된 클라이언트 ID를 복사 (예: `123456789-abcdefg.apps.googleusercontent.com`)

## 2. OAuth 동의 화면 설정

### 2.1 스코프 설정
1. **API 및 서비스** → **OAuth 동의 화면**
2. **스코프 추가 또는 삭제**
   - 기본 스코프:
     - ✅ `email` (이메일 주소)
     - ✅ `profile` (기본 프로필 정보)
     - ✅ `openid` (OpenID Connect)

### 2.2 테스트 사용자 추가 (개발 중)
- 개발 중에는 테스트 사용자만 로그인 가능
- **테스트 사용자** 섹션에서 본인 이메일 추가

### 2.3 앱 게시 (프로덕션)
- 프로덕션 배포 시 **앱 게시** 필요
- 검수 과정이 필요할 수 있음

## 3. 환경 변수 설정

### 3.1 프론트엔드 (React)
프로젝트 루트에 `.env` 파일 생성 또는 기존 파일에 추가:

```env
REACT_APP_GOOGLE_CLIENT_ID=your_google_client_id_here
```

**주의**: 
- `REACT_APP_` 접두사 필수
- 클라이언트 ID 사용 (시크릿 키 아님)
- `.env` 파일은 `.gitignore`에 추가하여 Git에 커밋하지 않도록 주의

### 3.2 백엔드 (Django)
프로젝트 루트에 `.env` 파일 생성 또는 `settings.py`에 직접 설정:

```env
GOOGLE_CLIENT_ID=your_google_client_id_here
```

또는 `settings.py`에서:
```python
GOOGLE_CLIENT_ID = os.getenv('GOOGLE_CLIENT_ID', 'your_google_client_id_here')
```

**중요**: 프론트엔드와 백엔드에서 **같은 클라이언트 ID**를 사용합니다.

## 4. 패키지 설치 확인

### 4.1 프론트엔드
```bash
cd web
npm install @react-oauth/google
```

### 4.2 백엔드
```bash
cd backend
pip install google-auth
```

`requirements.txt`에 이미 포함되어 있는지 확인:
```bash
grep google-auth backend/requirements.txt
```

## 5. 코드 확인 사항

### 5.1 프론트엔드
- `web/src/components/SocialLogin.tsx`에서 `GoogleOAuthProvider`와 `GoogleLogin` 사용 확인
- `GOOGLE_CLIENT_ID` 환경 변수 사용 확인

### 5.2 백엔드
- `backend/accounts/serializers.py`의 `validate_google_token` 메서드 확인
- `id_token.verify_oauth2_token`으로 토큰 검증
- 이메일 정보 추출: `idinfo.get('email')`

## 6. 구글 로그인의 장점

✅ **사업자 등록 불필요**: 개인 개발자도 바로 사용 가능
✅ **이메일 정보 자동 포함**: 기본 스코프에 이메일 포함
✅ **간편한 설정**: 카카오보다 설정이 간단
✅ **안정적인 서비스**: 구글의 안정적인 인프라

## 7. 테스트 체크리스트

- [ ] Google Cloud Console에서 프로젝트 생성 완료
- [ ] OAuth 동의 화면 구성 완료
- [ ] OAuth 클라이언트 ID 생성 완료 (웹 애플리케이션)
- [ ] 승인된 JavaScript 원본 설정 완료
- [ ] 승인된 리디렉션 URI 설정 완료
- [ ] 테스트 사용자 추가 완료 (개발 중)
- [ ] 프론트엔드 `.env` 파일에 `REACT_APP_GOOGLE_CLIENT_ID` 설정
- [ ] 백엔드 환경 변수 또는 `settings.py`에 `GOOGLE_CLIENT_ID` 설정
- [ ] 개발 서버 재시작 (환경 변수 변경 시)
- [ ] 구글 로그인 버튼 클릭 테스트
- [ ] 이메일 정보 수신 확인

## 8. 주의사항

1. **클라이언트 ID vs 시크릿 키**
   - 프론트엔드와 백엔드 모두 **클라이언트 ID**를 사용합니다
   - 클라이언트 시크릿은 사용하지 않습니다 (웹 애플리케이션의 경우)

2. **도메인 설정**
   - 개발 환경: `http://localhost:3000`
   - 프로덕션 환경: 실제 도메인으로 변경 필요

3. **테스트 사용자**
   - 개발 중에는 테스트 사용자만 로그인 가능
   - 프로덕션 배포 전에 앱을 게시해야 합니다

4. **보안**
   - 클라이언트 ID는 공개되어도 안전하지만, 불필요한 공개는 피하세요
   - `.env` 파일은 `.gitignore`에 추가하세요

## 9. 문제 해결

### 구글 로그인 버튼이 표시되지 않음
- `REACT_APP_GOOGLE_CLIENT_ID` 환경 변수 확인
- 개발 서버 재시작 확인
- 브라우저 콘솔 에러 확인

### "redirect_uri_mismatch" 오류
- Google Cloud Console의 승인된 리디렉션 URI 확인
- 실제 사용하는 도메인과 일치하는지 확인

### "access_denied" 오류
- 테스트 사용자 목록에 본인 이메일이 추가되어 있는지 확인
- OAuth 동의 화면 설정 확인

### 이메일 정보를 받지 못함
- 구글 계정에 이메일이 등록되어 있는지 확인
- OAuth 동의 화면의 스코프에 `email`이 포함되어 있는지 확인

## 10. 카카오 vs 구글 로그인 비교

| 항목 | 카카오 로그인 | 구글 로그인 |
|------|-------------|------------|
| 사업자 등록 필요 | ✅ 필요 (이메일 수신 시) | ❌ 불필요 |
| 설정 난이도 | 중간 | 쉬움 |
| 이메일 정보 | 조건부 | 기본 제공 |
| 사용자 인증 | 카카오 계정 | 구글 계정 |
| 국내 사용자 | 많음 | 보통 |
| 해외 사용자 | 적음 | 많음 |

## 참고 링크

- [Google Cloud Console](https://console.cloud.google.com/)
- [Google OAuth 2.0 문서](https://developers.google.com/identity/protocols/oauth2)
- [@react-oauth/google 문서](https://www.npmjs.com/package/@react-oauth/google)

