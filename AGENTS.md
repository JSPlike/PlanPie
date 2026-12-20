# AGENTS.md — PlanPie 에이전트 작업 규칙

이 파일은 이 저장소에서 작업하는 **모든 AI 에이전트와 사람**이 따르는 단일 규칙 원본이다. 사용하는 모델·도구와 관계없이 작업 시작 전에 이 파일을 먼저 읽는다.

## 0. 원칙
- **규칙은 이 파일과 `docs/`에만 둔다.** 특정 에이전트 전용 설정 파일(`CLAUDE.md`, `GEMINI.md`, `.cursor/`, `.claude/`, `.github/copilot-instructions.md` 등)은 만들지 않는다. 도구가 이 파일을 자동으로 읽지 않으면, 세션 시작 시 "AGENTS.md를 읽고 따르라"고 지시한다.
- 검증·포맷·가드레일은 에이전트 기능이 아니라 `scripts/`의 스크립트로 실행한다.
- 코드로 알 수 있는 사실은 문서에 중복해 쓰지 않는다.

## 1. 작업 시작 전 읽을 것
1. 이 파일
2. `docs/progress.md` — 최근 세션 인수인계와 검증 기준선(맨 위 항목)
3. `docs/tasks/backlog.md` — 작업 목록 (ID·우선순위·상태)
4. `docs/harness/workflow.md` — 작업 루프, Done 정의, 멈춤 규칙
5. 권한 관련 작업이면 `docs/architecture/domain-model.md`의 권한 매트릭스

## 2. 절대 규칙
- `main`에 직접 push·force push 금지. 작업은 개인 브랜치(`dev_<이름>`)에서 하고 PR로 merge한다.
- 이미 커밋된 migration 파일 수정·삭제 금지. 스키마 변경은 새 migration으로.
- `.env`, 키, 비밀번호 등 시크릿 커밋 금지.
- 의존성 추가, 모델 스키마 변경, 배포 설정 변경은 사람 승인 후 진행.
- 권한이 걸린 API를 수정하면 권한 테스트를 함께 작성한다 (기준: `docs/architecture/domain-model.md` §3).
- 완료 보고 전 `bash scripts/verify.sh`를 실행하고 결과(실패 포함)를 그대로 보고한다.
- `git commit --no-verify` 등으로 hook을 우회하지 않는다. 상세: `docs/harness/guardrails.md`.
- UI 문자열과 코드 주석은 한국어.

## 3. 프로젝트 개요
PlanPie는 공유 캘린더 앱이다. Django REST 백엔드(`backend/`), React + TypeScript 웹(`web/`, Create React App), 초기 단계 React Native 앱(`mobile/`, `src/services/api.ts`와 `src/types`만 작성됨).

## 4. 명령어
개발 스크립트는 macOS/Linux용 bash(`lsof`, `pkill`, `venv/bin/activate`)다. Windows에서는 Git Bash에서 실행하거나 명령을 직접 실행한다. Git Bash에는 `make`가 기본 설치되어 있지 않다.

```bash
./run_dev.sh        # backend + web 백그라운드 실행, LAN 접근 가능(0.0.0.0) — 같은 Wi-Fi 폰 테스트용; 로그 logs/*.log, PID logs/*.pid
./stop_dev.sh       # run_dev.sh로 띄운 프로세스 종료
./run_local.sh      # backend(settings_local) + web 포그라운드 실행
```
README의 `./run_docker.sh`가 쓰는 `docker-compose.dev.yml`은 **저장소에 없다**.

Backend (`backend/`에서, venv는 `backend/venv`):
```bash
export DJANGO_SETTINGS_MODULE=config.settings_local
python manage.py runserver
python manage.py makemigrations && python manage.py migrate
python manage.py test                                         # 전체 테스트
python manage.py test calendars.tests.SomeTestCase.test_method  # 단일 테스트
```

Web (`web/`에서):
```bash
npm start                 # localhost:3000
npm run start:network     # LAN 접근 가능 dev 서버
npm run build
npm test                  # Jest watch 모드; 단일 파일: npm test -- src/App.test.tsx
```

Mobile (`mobile/`에서): `npm start`, `npm run android`, `npm run ios`, `npm run lint`, `npm test`.

하네스 스크립트 (make 없이 실행):
```bash
bash scripts/verify.sh [backend|web]   # 완료 판정 기준. 종료코드 0 = 통과
bash scripts/guard.sh                  # 스테이징된 변경의 보호 규칙 검사 (pre-commit에서 자동 실행)
bash scripts/smoke_api.sh              # 실행 중인 로컬 서버에 API 시나리오 테스트 (테스트 데이터 생성됨)
git config core.hooksPath .githooks    # clone 후 1회: pre-commit 등록
```

## 5. Settings 모듈
- `config.settings` — `manage.py` 기본값, `run_dev.sh`가 사용. PostgreSQL `plan_pie_db`(postgres/postgres @ 127.0.0.1) **와 Redis**(127.0.0.1:6379, 캐시) 필요.
- `config.settings_local` — 같은 DB, 인메모리 캐시(Redis 불필요).
- `config.settings_docker` — DB 호스트 `db`, Redis 호스트 `redis`.

## 6. Backend 아키텍처
- 앱: `accounts`(커스텀 `User` = `AUTH_USER_MODEL`, PK는 UUID; `SocialAccount`; Google/Kakao 소셜 로그인), `calendars`(캘린더 도메인 로직 전부), `api`(빈 placeholder).
- 인증: SimpleJWT(access 1h, refresh 7d, rotation). DRF 기본 권한 `IsAuthenticated`; 공개 엔드포인트는 `AllowAny`로 명시(예: `get_by_share_token`). `accounts.backends.EmailBackend`로 이메일/사용자명 로그인.
- URL: `config/urls.py`가 `api/accounts/`, `api/token/…`를 마운트하고 `calendars.urls`를 루트에 include. `calendars/urls.py`는 `api/` 아래 DRF router(`calendars`, `events`, `checklists`, `holidays`) **와** 여러 `CalendarViewSet` `@action`을 명시 경로로 수동 매핑(router include보다 먼저 선언). viewset action을 추가하면 명시 경로가 필요한지 확인한다. 현재 일부 수동 매핑은 존재하지 않는 action을 가리킨다(backlog T-011~T-017).
- 도메인 모델(`calendars/models.py`): `Calendar`(UUID pk, `owner`, 자동 생성 `share_token`), `CalendarMember`(역할 `admin`/`member`, 캘린더+유저 unique), `CalendarInvitation`, `CalendarTag`, `Event`(캘린더 소속, 선택적 tag, `created_by`), `Checklist`/`ChecklistItem`, `Holiday`. 접근은 멤버십 기반: queryset을 사용자가 속한 캘린더로 필터링.
- `calendars/signals.py`(`apps.py`에서 등록)가 캘린더 생성 후 `transaction.on_commit`으로 기본 태그 10개(`DEFAULT_TAG_NAMES`/`DEFAULT_TAG_COLORS`) 생성.
- Serializer가 사용자별 권한 플래그(`is_admin`, `can_leave`, `can_delete`, 일정 수정/삭제 권한)를 계산하며 프론트가 이에 의존한다. `calendars/README.md` 참고.
- 공유 링크는 `settings.FRONTEND_URL` + `/calendar/join/<token>`.

## 7. Web 아키텍처
- `src/services/api.ts`: JWT 인터셉터가 있는 axios 인스턴스(토큰은 `localStorage`의 `access_token`/`refresh_token`)와 인증 API. `src/services/calendarApi.ts`: 캘린더/일정/태그/멤버/공유/체크리스트/공휴일 API.
- API base URL: `REACT_APP_API_URL`이 있으면 사용; 없으면 development에서 LAN IP로 접속한 경우(폰 테스트) `http://<그 호스트>:8000/api`; 그 외 `http://localhost:8000/api`. API 설정을 건드릴 때 이 로직을 유지한다 — `run_dev.sh` 모바일 브라우저 테스트가 여기에 의존한다.
- 상태: `contexts/AuthContext.tsx`(사용자/세션), `contexts/CalendarContext.tsx`(현재 캘린더, 일정, 태그).
- 라우팅: `src/routes/AppRoutes.tsx`; `PrivateRoute requireCalendar`는 캘린더가 없는 사용자를 생성 화면으로 보낸다. 공개 라우트: `/login`, `/register`, `/verify-email`, `/calendar/invite/:token`, `/calendar/join/:token`.
- 캘린더 UI 컴포넌트는 `src/components/Calendar/`(월 그리드, 주/일 뷰, 좌우 패널, 일정 모달, 태그 설정, 멤버 목록, 공유 링크). 대부분 CSS Modules(`*.module.css`).
- 사용자 흐름도: `docs/product/user-flow.md`

## 8. 배포
- `deploy/`: EC2 dev 서버용 Docker Compose 구성(`deploy/nginx.conf`는 `/api/` 경로를 그대로 backend에 전달, gunicorn 사용).
- `nginx/default.conf`(구버전)는 `proxy_pass http://backend:8000/;`로 `/api/` 접두어를 제거한다 — `deploy/nginx.conf`와 동작이 다르니 주의.

## 9. 문서 지도
| 알고 싶은 것 | 문서 |
|---|---|
| 작업 루프, Done 정의 | `docs/harness/workflow.md` |
| 검증 방법·통과 기준 | `docs/harness/verification.md` |
| 금지/승인 필요 행동 상세 | `docs/harness/guardrails.md` |
| 실행 환경·env 변수 | `docs/harness/environment.md` |
| 구성도, 모델·권한 매트릭스, API 계약 | `docs/architecture/` |
| 코딩·Git 규칙 | `docs/conventions/` |
| 할 일 / 진행 기록 / 결정 기록 | `docs/tasks/`, `docs/progress.md`, `docs/decisions/` |
| 사용자 화면 흐름 | `docs/product/user-flow.md` |
| 외부 연동(Google/Kakao/공휴일 API) 설정 | `docs/setup/` |
| 하네스 파일 목록·작성 순서 | `docs/HarnessMakeProcess.md` |

문서와 코드가 다르면 코드가 사실이다. 차이를 발견하면 문서를 고치거나 backlog에 추가한다.
