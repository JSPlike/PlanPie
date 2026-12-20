# 구글 로그인 401 오류 빠른 해결 가이드

## 즉시 확인할 사항

### 1. 프론트엔드 환경 변수 확인

`web/.env` 파일을 열고 다음이 있는지 확인:

```env
REACT_APP_GOOGLE_CLIENT_ID=518366335688-rpbtm7idkkn1vr2live9512i1v6mhl08.apps.googleusercontent.com
```

**중요:**
- 파일이 없으면 생성
- 값에 따옴표 없이 입력
- 공백 없이 입력
- `.env` 파일은 `web` 폴더 안에 있어야 함

### 2. 개발 서버 재시작

환경 변수를 변경했다면 **반드시** 재시작:

```bash
cd web
# 서버 중지 (Ctrl+C)
npm start
```

### 3. 브라우저 콘솔 확인

1. 개발자 도구 (F12) 열기
2. Console 탭 확인
3. 다음 메시지 확인:
   ```
   🔍 [구글 로그인 디버깅]
     - REACT_APP_GOOGLE_CLIENT_ID: ...
     - 사용할 클라이언트 ID: ...
   ```

### 4. Google Cloud Console 확인

[Google Cloud Console](https://console.cloud.google.com/apis/credentials)에서:

1. **사용자 인증 정보** → OAuth 2.0 클라이언트 ID 클릭
2. **승인된 JavaScript 원본**에 다음 추가:
   ```
   http://localhost:3000
   http://127.0.0.1:3000
   ```
3. **승인된 리디렉션 URI**에 다음 추가:
   ```
   http://localhost:3000
   http://127.0.0.1:3000
   ```
4. **저장** 클릭

### 5. 테스트 사용자 추가 (개발 중)

1. **OAuth 동의 화면** 메뉴로 이동
2. **테스트 사용자** 섹션에서 본인 이메일 추가
3. 저장

## 문제가 계속되면

1. 브라우저 콘솔의 에러 메시지 전체 복사
2. Network 탭에서 실패한 요청 확인
3. Google Cloud Console에서 클라이언트 ID가 올바른지 확인

## 체크리스트

- [ ] `web/.env` 파일에 `REACT_APP_GOOGLE_CLIENT_ID` 설정됨
- [ ] 클라이언트 ID 값이 `.apps.googleusercontent.com`로 끝남
- [ ] 환경 변수 변경 후 개발 서버 재시작함
- [ ] Google Cloud Console의 승인된 JavaScript 원본에 `http://localhost:3000` 추가됨
- [ ] Google Cloud Console의 승인된 리디렉션 URI에 `http://localhost:3000` 추가됨
- [ ] 테스트 사용자로 본인 이메일 추가됨
- [ ] 브라우저 캐시 삭제함

