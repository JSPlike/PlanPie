# 구글 로그인 401 invalid_client 오류 해결 가이드

## 오류 원인

`401: invalid_client` 오류는 구글 OAuth 클라이언트 ID가 잘못되었거나 설정이 올바르지 않을 때 발생합니다.

## 해결 방법

### 1. 환경 변수 확인

#### 프론트엔드 (React)
`web/.env` 파일에 다음이 있는지 확인:
```env
REACT_APP_GOOGLE_CLIENT_ID=your_actual_client_id_here
```

**중요 사항:**
- `REACT_APP_` 접두사 필수
- 클라이언트 ID는 `xxxxx-xxxxx.apps.googleusercontent.com` 형식
- 값에 따옴표나 공백이 없어야 함
- `.env` 파일 수정 후 **개발 서버 재시작 필수**

#### 백엔드 (Django)
`backend/.env` 파일 또는 `settings.py`에 다음이 있는지 확인:
```env
GOOGLE_CLIENT_ID=your_actual_client_id_here
```

**중요:** 프론트엔드와 백엔드에서 **같은 클라이언트 ID**를 사용해야 합니다.

### 2. Google Cloud Console 설정 확인

1. [Google Cloud Console](https://console.cloud.google.com/) 접속
2. **API 및 서비스** → **사용자 인증 정보** 이동
3. OAuth 2.0 클라이언트 ID 확인:
   - **애플리케이션 유형**: 웹 애플리케이션
   - **승인된 JavaScript 원본**에 다음 추가:
     - `http://localhost:3000`
     - `http://127.0.0.1:3000`
     - 실제 사용하는 도메인
   - **승인된 리디렉션 URI**에 다음 추가:
     - `http://localhost:3000`
     - `http://127.0.0.1:3000`

### 3. 클라이언트 ID 형식 확인

올바른 형식:
```
123456789-abcdefghijklmnopqrstuvwxyz.apps.googleusercontent.com
```

잘못된 예:
- `YOUR_GOOGLE_CLIENT_ID` (기본값)
- `google-client-id` (예시 값)
- 따옴표 포함: `"123456789-..."` ❌
- 공백 포함: `123456789-... ` ❌

### 4. 개발 서버 재시작

환경 변수를 변경한 경우:
```bash
# 프론트엔드
cd web
npm start  # 또는 개발 서버 재시작

# 백엔드
cd backend
source venv/bin/activate
python manage.py runserver  # 또는 서버 재시작
```

### 5. 브라우저 캐시 및 쿠키 삭제

1. 개발자 도구 (F12) 열기
2. Application 탭 → Storage → Clear site data
3. 또는 시크릿 모드에서 테스트

### 6. Google Cloud Console에서 클라이언트 ID 재생성

문제가 계속되면:
1. Google Cloud Console에서 기존 클라이언트 ID 삭제
2. 새 클라이언트 ID 생성
3. 환경 변수 업데이트
4. 서버 재시작

## 체크리스트

- [ ] `web/.env` 파일에 `REACT_APP_GOOGLE_CLIENT_ID` 설정됨
- [ ] `backend/.env` 또는 `settings.py`에 `GOOGLE_CLIENT_ID` 설정됨
- [ ] 프론트엔드와 백엔드의 클라이언트 ID가 동일함
- [ ] 클라이언트 ID 형식이 올바름 (`.apps.googleusercontent.com`로 끝남)
- [ ] Google Cloud Console의 승인된 JavaScript 원본에 `http://localhost:3000` 추가됨
- [ ] Google Cloud Console의 승인된 리디렉션 URI에 `http://localhost:3000` 추가됨
- [ ] 환경 변수 변경 후 개발 서버 재시작함
- [ ] 브라우저 캐시 삭제함

## 디버깅 팁

### 프론트엔드에서 클라이언트 ID 확인
브라우저 콘솔에서:
```javascript
console.log('Google Client ID:', process.env.REACT_APP_GOOGLE_CLIENT_ID);
```

### 백엔드에서 클라이언트 ID 확인
Django 서버 로그에서 경고 메시지 확인:
```
⚠️ 경고: GOOGLE_CLIENT_ID가 설정되지 않았습니다.
```

### 네트워크 탭 확인
1. 개발자 도구 → Network 탭
2. 구글 로그인 버튼 클릭
3. 실패한 요청 확인
4. Response에서 오류 메시지 확인

## 추가 참고

- [Google OAuth 2.0 문서](https://developers.google.com/identity/protocols/oauth2)
- [@react-oauth/google 문서](https://www.npmjs.com/package/@react-oauth/google)

