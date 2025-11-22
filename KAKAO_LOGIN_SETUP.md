# 카카오 로그인 설정 가이드

## 1. 카카오 개발자 계정 및 앱 등록

### 1.1 카카오 개발자 계정 생성
1. [카카오 개발자 콘솔](https://developers.kakao.com/) 접속
2. 카카오 계정으로 로그인
3. 내 애플리케이션 → 애플리케이션 추가하기

### 1.2 앱 정보 입력
- **앱 이름**: PlanPie (또는 원하는 이름)
- **사업자명**: 개인/회사명
- **앱 실행 환경**: Web 선택

## 2. 플랫폼 등록

### 2.1 웹 플랫폼 등록
1. 내 애플리케이션 → 앱 선택 → 플랫폼 설정
2. **Web 플랫폼 추가**
   - 사이트 도메인: `http://localhost:3000` (개발 환경)
   - 사이트 도메인: `https://planpie.com` (프로덕션 환경)

### 2.2 Redirect URI 설정
1. 내 애플리케이션 → 앱 선택 → 제품 설정 → 카카오 로그인
2. **Redirect URI 등록**
   - 개발: `http://localhost:3000`
   - 프로덕션: `https://planpie.com`

## 3. 카카오 로그인 활성화

1. 내 애플리케이션 → 앱 선택 → 제품 설정 → 카카오 로그인
2. **활성화 설정**: ON
3. **OpenID Connect 활성화**: OFF (일반 카카오 로그인 사용 시)

## 4. 동의 항목 설정

1. 내 애플리케이션 → 앱 선택 → 제품 설정 → 카카오 로그인 → 동의항목
2. **필수 동의 항목**:
   - ✅ 닉네임 (필수)
   - ✅ 카카오계정(이메일) (필수 또는 선택)
3. **선택 동의 항목**:
   - 프로필 사진 (선택)

**중요**: 이메일 정보를 받으려면 **카카오계정(이메일)** 동의 항목을 필수 또는 선택으로 설정해야 합니다.

## 5. REST API 키 발급

1. 내 애플리케이션 → 앱 선택 → 앱 키
2. **REST API 키** 복사 (JavaScript 키가 아님!)

## 6. 환경 변수 설정

### 6.1 프론트엔드 (React)
프로젝트 루트에 `.env` 파일 생성 또는 기존 파일에 추가:

```env
REACT_APP_KAKAO_APP_KEY=your_rest_api_key_here
```

**주의**: 
- `REACT_APP_` 접두사 필수
- REST API 키 사용 (JavaScript 키 아님)
- `.env` 파일은 `.gitignore`에 추가하여 Git에 커밋하지 않도록 주의

### 6.2 백엔드 (Django)
프로젝트 루트에 `.env` 파일 생성 또는 `settings.py`에 직접 설정:

```env
KAKAO_REST_API_KEY=your_rest_api_key_here
```

또는 `settings.py`에서:
```python
KAKAO_REST_API_KEY = os.getenv('KAKAO_REST_API_KEY', 'your_rest_api_key_here')
```

## 7. 코드 확인 사항

### 7.1 프론트엔드
- `web/src/components/SocialLogin.tsx`에서 `KAKAO_APP_KEY` 사용 확인
- 카카오 SDK 초기화 코드 확인
- `scope: 'profile_nickname,account_email'` 설정 확인

### 7.2 백엔드
- `backend/accounts/serializers.py`의 `validate_kakao_token` 메서드 확인
- 카카오 API 호출 URL 확인: `https://kapi.kakao.com/v2/user/me`

## 8. 테스트 체크리스트

- [ ] 카카오 개발자 콘솔에서 앱 등록 완료
- [ ] 웹 플랫폼 등록 완료
- [ ] Redirect URI 설정 완료
- [ ] 카카오 로그인 활성화 완료
- [ ] 동의 항목 설정 완료 (닉네임, 이메일)
- [ ] REST API 키 발급 완료
- [ ] 프론트엔드 `.env` 파일에 `REACT_APP_KAKAO_APP_KEY` 설정
- [ ] 백엔드 환경 변수 또는 `settings.py`에 `KAKAO_REST_API_KEY` 설정
- [ ] 개발 서버 재시작 (환경 변수 변경 시)
- [ ] 카카오 로그인 버튼 클릭 테스트
- [ ] 이메일 정보 수신 확인

## 9. 주의사항

1. **REST API 키 vs JavaScript 키**
   - 프론트엔드에서는 **REST API 키**를 사용합니다
   - JavaScript 키는 사용하지 않습니다

2. **도메인 설정**
   - 개발 환경: `http://localhost:3000`
   - 프로덕션 환경: 실제 도메인으로 변경 필요

3. **이메일 정보 수신**
   - 카카오 계정에 이메일이 등록되어 있어야 함
   - 동의 항목에서 이메일을 필수 또는 선택으로 설정해야 함
   - 사용자가 이메일 제공에 동의해야 함

4. **보안**
   - REST API 키는 절대 공개 저장소에 커밋하지 마세요
   - `.env` 파일은 `.gitignore`에 추가하세요

## 10. 문제 해결

### 카카오 SDK 초기화 실패
- REST API 키가 올바른지 확인
- 네트워크 연결 확인
- 브라우저 콘솔 에러 확인

### 이메일 정보를 받지 못함
- 카카오 개발자 콘솔에서 동의 항목 확인
- 사용자 카카오 계정에 이메일이 등록되어 있는지 확인
- `scope`에 `account_email`이 포함되어 있는지 확인

### Redirect URI 오류
- 카카오 개발자 콘솔의 Redirect URI 설정 확인
- 실제 사용하는 도메인과 일치하는지 확인

## 참고 링크

- [카카오 개발자 콘솔](https://developers.kakao.com/)
- [카카오 로그인 REST API 가이드](https://developers.kakao.com/docs/latest/ko/kakaologin/rest-api)
- [카카오 JavaScript SDK 가이드](https://developers.kakao.com/docs/latest/ko/getting-started/sdk-js)

