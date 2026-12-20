# Backlog

작업 선택 규칙과 상태 갱신 방법은 `docs/harness/workflow.md` 참고.
- **상태**: `todo` → `doing` → `done` / `blocked`
- **우선순위**: P0 보안·데이터 손실 > P1 기능 깨짐·성능 > P2 구조 개선 > P3 품질·인프라
- ID의 번호는 최초 분석 문서(2026-12-16)의 항목 번호와 같다. 새 작업은 마지막 번호 다음부터 붙인다.
- 완료 조건 공통: `docs/harness/workflow.md` §3 Done 정의 + 아래 "완료 조건" 열

## P0 — 보안 / 권한

| ID | 상태 | 작업 | 관련 파일 | 완료 조건 |
|---|---|---|---|---|
| T-001 | todo | 일정 생성 시 권한 검사가 무력화됨: `data.get('calendar') or self.instance.calendar if self.instance else None` 연산자 우선순위 버그로, 생성할 때 calendar가 항상 None이 되어 아무 로그인 사용자나 임의 캘린더에 일정을 생성할 수 있음 | `calendars/serializers.py` (EventSerializer.validate) | 비회원이 일정 생성 시 400/403 테스트 통과 |
| T-002 | todo | 캘린더 수정·삭제에 관리자 검사가 없어 일반 멤버가 캘린더를 삭제·변경 가능 | `calendars/views.py` (CalendarViewSet) | member의 PATCH/DELETE가 403인 테스트 |
| T-003 | todo | 일정 삭제가 `Event.can_delete`를 쓰지 않음. 수정 시 `calendar`를 다른 캘린더로 옮기는 것도 막아야 함 | `calendars/views.py` (EventViewSet) | 작성자 아닌 member 삭제 403, 캘린더 이동 거부 테스트 |
| T-004 | todo | 체크리스트를 만들 때 캘린더 멤버인지 검사하지 않음. `stats`가 `Calendar.objects.get`으로 직접 조회해 캘린더 존재 여부가 노출됨 | `calendars/serializers.py`, `views.py` (Checklist) | 비회원 생성 403/400, stats 404 통일 테스트 |
| T-005 | todo | 프로필 PATCH가 `UserSerializer`를 써서 `email`, `is_verified`를 사용자가 직접 변경 가능 → `UpdateProfileSerializer`로 교체 | `accounts/views.py` (UserView.patch) | is_verified 변경이 무시되는 테스트 |
| T-006 | todo | 공유 토큰 공개 API가 전체 CalendarSerializer(멤버 이메일, share_token)를 비로그인 사용자에게 반환 → 공개용 경량 serializer로 분리 | `calendars/views.py` (get_by_share_token) | 응답에 이메일·토큰 없음 테스트 |
| T-007 | todo | 소셜 로그인이 이메일만 같으면 기존 계정에 자동 연결 → 제공자가 인증한 이메일(`email_verified`)일 때만 연결 | `accounts/views.py` (SocialLoginView) | 미인증 이메일은 연결 안 됨 테스트(mock) |
| T-008 | todo | `BLACKLIST_AFTER_ROTATION`인데 token_blacklist 앱이 없어 로그아웃·토큰 교체가 무효. 프론트 logout이 서버를 호출하지 않음 | `config/settings.py`, `web/src/services/api.ts` | 로그아웃 후 refresh 실패 테스트 (⚠️ 설정 변경·migration: 승인 필요) |
| T-009 | todo | 운영 기본값이 위험함(SECRET_KEY, DEBUG=True, ALLOWED_HOSTS=*, CORS 전체 허용, GOOGLE_CLIENT_ID 하드코딩). `LoginView`의 `print(request.data)`가 비밀번호를 출력함 | `config/settings*.py`, `accounts/views.py` | 운영 env 누락 시 기동 실패, print 제거 (⚠️ 설정: 승인 필요) |
| T-010 | todo | 요청 횟수 제한 없음: login, register, check-email(이메일 존재 여부 탐색 가능), resend-verification, share 조회 | `config/settings.py`, `accounts/views.py` | DRF throttle 적용, 초과 시 429 테스트 |

## P1 — API 누락 / 불일치 (프론트가 호출하지만 500·404 발생)

| ID | 상태 | 작업 | 관련 파일 | 완료 조건 |
|---|---|---|---|---|
| T-011 | todo | `leave` 구현 (소유자는 불가, 멤버만 탈퇴) | `calendars/views.py`, `urls.py` | 소유자 400, 멤버 탈퇴 성공 테스트 |
| T-012 | todo | `stats` 구현 (`CalendarStatsSerializer` 이미 있음) | 〃 | 멤버만 조회 가능 테스트 |
| T-013 | todo | `reset_tags` 구현 (`signals.py`의 기본 태그 로직 재사용) | 〃, `signals.py` | admin만, 기본 10개 복원 테스트 |
| T-014 | todo | `remove_member`, `change_role` 구현. URL `<int:user_id>` → `<uuid:user_id>` (User PK는 UUID) | 〃 | admin만, 소유자 보호 테스트 |
| T-015 | todo | 초대 기능: `invite`/`invitations`/`cancel_invitation` + 주석 처리된 received/accept/decline 활성화. 메일 템플릿 `calendars/invitation_email.html` 없음, SMTP 실패 시 500 | `calendars/views.py`, `urls.py`, templates | 초대→수락 흐름 테스트 (하위 작업으로 분할 권장) |
| T-016 | todo | 초대 정보 조회 API(`getInvitationInfo`) 추가 — `JoinCalendar.tsx`에서 주석 처리된 상태 | `calendars/views.py`, `web/.../JoinCalendar.tsx` | 토큰 유효/만료 응답 테스트 |
| T-017 | todo | `/calendars/<calendar_id>/events/`가 URL kwarg 대신 query param을 읽어 항상 400 (`CalendarDetail.tsx`가 사용 중) | `calendars/views.py` (calendar_events) | 200 + 해당 캘린더 일정만 반환 테스트 |
| T-018 | todo | `update_tags` 입력 검증 없음(`UpdateTagsSerializer` 미사용). (calendar, color) 중복 시 IntegrityError로 500 | `calendars/views.py` | 중복 색상 400 테스트 |
| T-019 | todo | `join_by_link` 동시 요청 시 IntegrityError로 500 → `get_or_create` | `calendars/views.py` | 중복 참여가 400으로 처리됨 |
| T-020 | todo | 체크리스트 항목 API를 `/checklists/<id>/items/<item_id>/` REST 형태로 정리. `delete_item`이 204인데 본문을 반환 | `calendars/views.py`, `web/.../calendarApi.ts` | ⚠️ API 계약 변경: 승인 필요 |
| T-021 | todo | 비밀번호 재설정(분실) API 없음. 미인증 사용자 제한 정책 없음 | `accounts/` | 정책 결정 후 구현 (승인 필요) |
| T-044 | todo | **삭제가 서버에 반영되지 않음**: `deleteEvent`/`deleteCalendar`가 로컬 state만 수정하고 API를 호출하지 않음 → 새로고침하면 복구됨. 캘린더 삭제 UI도 연결 안 됨 | `web/src/contexts/CalendarContext.tsx`, `CalendarLeftSide.tsx` | 삭제 후 새로고침해도 사라져 있음 |

## P1 — 성능

| ID | 상태 | 작업 | 관련 파일 | 완료 조건 |
|---|---|---|---|---|
| T-022 | todo | 일정 조회에 기간 필터가 없음: 전체 일정을 받아 클라이언트에서 거름 → `calendar_id`, `start`, `end` 필터 추가 + 프론트가 보이는 범위만 요청 | `calendars/views.py`, `CalendarContext.tsx` | 범위 밖 일정 제외 테스트 |
| T-023 | todo | N+1 쿼리: CalendarSerializer(members/tags/count), EventSerializer(권한 계산), checklist stats | `calendars/serializers.py`, `views.py` | `assertNumQueries` 테스트 |
| T-024 | todo | Redis 캐시가 설정만 있고 사용처 없음 → 공휴일 캐싱에 쓰거나 Redis 의존 제거 | `config/settings.py`, `views.py` | 결정 후 반영 |
| T-025 | todo | 목록 API 페이지네이션 정책 결정 (현재 전부 꺼져 있음) | `config/settings.py` | ⚠️ API 계약 변경: 승인 필요 |

## P2 — 애플리케이션 아키텍처

| ID | 상태 | 작업 | 관련 파일 |
|---|---|---|---|
| T-026 | todo | 권한 검사를 `calendars/permissions.py`(IsCalendarMember / IsCalendarAdmin / IsEventOwnerOrAdmin)로 모으기. `can_edit_event`처럼 이름과 의미가 어긋난 메서드 정리 | `calendars/` |
| T-027 | todo | 주소 매핑 통일: 수동 `as_view` 매핑 대신 `@action(url_path=…)` + router(필요 시 nested router) | `calendars/urls.py` |
| T-028 | todo | 서비스 계층 분리(초대·참여·역할변경·메일), 두 벌로 중복된 `_send_verification_email` 통합 | `calendars/`, `accounts/views.py` |
| T-029 | todo | 소유자도 `CalendarMember`에 포함시켜 `Q(owner)\|Q(members)` + `distinct()` 제거 | `calendars/models.py` (⚠️ 스키마/데이터 migration: 승인 필요) |
| T-030 | todo | 에러 응답 형식 통일 (custom exception handler: `{code, message, details}`) | `config/`, 프론트 에러 처리 |
| T-031 | todo | OpenAPI 문서(drf-spectacular) + `/api/v1/` 버저닝 검토, 스키마로 web/mobile 타입 생성 | (⚠️ 의존성: 승인 필요) |
| T-032 | todo | 메일 발송·공휴일 동기화를 비동기 작업(Celery 또는 cron)으로 | (⚠️ 인프라: 승인 필요) |
| T-033 | todo | 빈 `api` 앱 정리, 쓰이지 않는 serializer(`CreateEventSerializer`, `UpdateEventSerializer`) 삭제 | `backend/api/`, `calendars/serializers.py` |
| T-034 | todo | 신규 기능 후보: 반복 일정(RRULE), 알림, 검색, 실시간 동기화, iCal | — (기획 필요) |

## P2 — Web 클라이언트

| ID | 상태 | 작업 | 관련 파일 |
|---|---|---|---|
| T-035 | todo | 토큰 갱신 시 새 refresh 토큰을 저장하지 않음. 401이 동시에 여러 개 오면 갱신 요청이 경쟁함 → 갱신 요청 하나로 큐잉 | `web/src/services/api.ts` |
| T-036 | todo | `getCalendarByShareToken`이 base URL 로직을 복제함 → 공용 함수 사용 | `web/src/services/calendarApi.ts` |
| T-037 | todo | `console.log`(토큰 출력 포함) 제거, `alert` 대신 토스트(react-toastify) | `web/src/**` |
| T-038 | todo | 서버 상태 관리에 react-query 도입 검토 | (⚠️ 의존성: 승인 필요) |
| T-045 | todo | ProfileWidget 메뉴의 `/events/create`, `/invitations`, `/notifications`, `/settings`가 존재하지 않는 경로라 404 | `web/src/components/Common/ProfileWidget.tsx` |
| T-046 | todo | `TagSettingsModal`, `ChecklistDashboard`가 어디서도 import되지 않음 → 화면에 연결하거나 삭제 | `web/src/components/Calendar/` |

## P3 — 품질 / 인프라

| ID | 상태 | 작업 | 관련 파일 |
|---|---|---|---|
| T-039 | todo | 테스트 없음 → P0 권한 경우, 공유 링크 참여, 소셜 로그인(mock) 테스트. CI 게이트 활성화(`.github/workflows/ci.yml.disabled` 또는 Jenkins 단계) | `*/tests.py`, CI |
| T-040 | todo | `nginx/default.conf`(접두어 제거)와 `deploy/nginx.conf` 불일치 정리. README의 `docker-compose.dev.yml`이 없음 | `nginx/`, `README.md` |
| T-041 | todo | `backend/media/calendar_images/*.jpg`가 git에 커밋됨 → 제거 + .gitignore | `.gitignore` |
| T-042 | todo | 업로드 이미지 크기·형식 제한, `color` 필드 hex 검증 | `calendars/serializers.py` |
| T-043 | todo | 구조화 로그·에러 모니터링, `/health` 엔드포인트 | `config/` |
| T-047 | todo | `web/src/App.test.tsx`가 CRA 기본 예제("learn react")라 항상 실패 → 실제 화면(로그인 리다이렉트 등)을 검증하는 테스트로 교체 | `web/src/App.test.tsx` |
| T-048 | todo | `settings_local`이 DB 계정(postgres/postgres)을 하드코딩함 → PC마다 비밀번호가 다르면 verify가 실패. `DB_*` 환경 변수를 읽도록 변경 (⚠️ 설정: 승인 필요) | `backend/config/settings_local.py` |
