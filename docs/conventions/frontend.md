# Frontend Conventions (React / TypeScript, `web/`)

## 1. API 호출
- 서버 호출은 `src/services/api.ts`(인증) / `src/services/calendarApi.ts`(도메인)에 함수로 정의하고, 컴포넌트는 그 함수만 호출한다. 컴포넌트에서 `axios`를 직접 쓰지 않는다.
- 공개 API도 같은 axios 설정을 재사용한다. base URL 결정 로직을 복제하지 않는다 (T-036).
- base URL 결정 로직(`REACT_APP_API_URL` → LAN IP → localhost)을 유지한다 — 폰 브라우저 테스트가 여기에 의존한다.
- 새 API 함수를 추가하면 `docs/architecture/api-contract.md`의 "프론트 함수" 열을 갱신한다.

## 2. 상태
- 로그인 정보: `contexts/AuthContext.tsx`. 캘린더·일정·태그: `contexts/CalendarContext.tsx`.
- **서버 데이터를 바꾸는 동작은 API 호출이 성공한 뒤 로컬 state를 갱신한다.** 로컬 state만 바꾸고 끝내지 않는다 (T-044 버그의 원인).
- 실패 시 state를 되돌리거나 다시 불러온다.

## 3. 타입
- 요청·응답 타입은 `src/types/*.types.ts`에 정의하고 API 함수 제네릭에 지정한다. `any`는 피한다.
- `npx tsc --noEmit`이 통과해야 한다 (verify.sh에 포함).

## 4. UI
- 스타일: CSS Modules(`Component.module.css`). 새 전역 CSS는 만들지 않는다.
- 사용자 알림: `react-toastify`의 `toast`. `alert` / `confirm`은 새로 쓰지 않는다.
- 권한에 따라 버튼을 숨길 때는 서버가 준 플래그(`is_admin`, `can_delete` 등)를 쓴다. 권한 규칙을 프론트에서 따로 계산하지 않는다.
- 라우트를 추가하면 `src/routes/AppRoutes.tsx`에 등록하고, 없는 경로로 이동하는 메뉴를 만들지 않는다 (T-045).
- UI 문자열은 한국어.

## 5. 로그
- `console.log`를 커밋하지 않는다. 특히 토큰·개인정보는 어떤 경우에도 출력하지 않는다.
- 꼭 필요한 오류 로그는 `console.error`.

## 6. 테스트
- 위치: 컴포넌트 옆 `*.test.tsx`. 실행: `CI=true npx react-scripts test --watchAll=false`.
- API는 `jest.mock('../services/calendarApi')`로 대체한다.
