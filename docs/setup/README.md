# Setup Guides — 외부 연동 설정

| 문서 | 내용 | 관련 환경 변수 |
|---|---|---|
| [GOOGLE_LOGIN_SETUP.md](./GOOGLE_LOGIN_SETUP.md) | Google Cloud 콘솔 OAuth 클라이언트 생성, 승인된 origin 설정 | `GOOGLE_CLIENT_ID`, `REACT_APP_GOOGLE_CLIENT_ID` |
| [GOOGLE_LOGIN_TROUBLESHOOTING.md](./GOOGLE_LOGIN_TROUBLESHOOTING.md) | 401 `invalid_client` 오류 원인과 해결 | 〃 |
| [QUICK_FIX_GOOGLE.md](./QUICK_FIX_GOOGLE.md) | Google 로그인 401 빠른 점검표 | 〃 |
| [KAKAO_LOGIN_SETUP.md](./KAKAO_LOGIN_SETUP.md) | Kakao 개발자 앱 등록, 플랫폼·Redirect URI 설정 | `KAKAO_REST_API_KEY`, `REACT_APP_KAKAO_APP_KEY` |
| [HOLIDAY_API_SETUP.md](./HOLIDAY_API_SETUP.md) | 공공데이터포털 특일 정보 API 키 발급, `sync_holidays` 실행 | `DATA_GO_KR_API_KEY` |

전체 환경 변수 목록과 로컬 실행 절차는 [`docs/harness/environment.md`](../harness/environment.md).
EC2 배포는 [`deploy/README.md`](../../deploy/README.md).
