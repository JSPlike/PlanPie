# PlanPie — API / AA(애플리케이션 아키텍처) 보완·추가 TODO

## Context
backend(`calendars`, `accounts`)와 web(`services/*.ts`, contexts, routes)을 대조 분석한 결과, 프론트가 호출하는 API 중 상당수가 백엔드에 미구현이고, 권한 검증 누락으로 인한 보안 구멍이 있음. 아래는 우선순위별 TODO. 분석 기준일: 2026-12-16 (branch dev_ssm).

---

## P0 — 보안/권한 (즉시)
1. **이벤트 생성 시 권한 검증 무력화** — `calendars/serializers.py:180` 연산자 우선순위 버그: `data.get('calendar') or self.instance.calendar if self.instance else None` → 생성 시 항상 `None` → 아무 로그인 사용자나 임의 캘린더 UUID로 일정 생성 가능. 괄호 수정 + 테스트.
2. **캘린더 수정/삭제 권한 없음** — `CalendarViewSet`의 기본 `update/partial_update/destroy`에 admin 체크 없음 → 일반 멤버가 캘린더 삭제·이름 변경 가능. `perform_update/perform_destroy`에서 `is_admin`/`can_delete` 확인 (또는 DRF permission class `IsCalendarAdmin`).
3. **이벤트 삭제 권한 없음** — `EventViewSet.destroy`가 `Event.can_delete` 미사용. 수정 시 `calendar` 필드를 다른 캘린더로 옮기는 것도 막기.
4. **체크리스트 생성 시 캘린더 멤버십 미검증** — `ChecklistSerializer`에 validate 없음 → 남의 캘린더에 체크리스트 생성 가능. `stats`도 `Calendar.objects.get` 직접 조회(존재 여부 노출).
5. **프로필 PATCH로 민감 필드 변경 가능** — `UserView.patch`가 `UserSerializer` 사용 → `email`, `is_verified` 등을 사용자가 직접 수정 가능. 이미 있는 `UpdateProfileSerializer`로 교체.
6. **공유 토큰 공개 API 정보 과다 노출** — `get_by_share_token`이 전체 `CalendarSerializer`(멤버 이메일·share_token 포함)를 익명에게 반환. 공개용 경량 serializer(이름/설명/색/멤버 수) 분리 + rate limit.
7. **소셜 로그인 이메일 자동 연결** — `SocialLoginView._get_or_create_user`가 email 일치 시 기존 계정에 바로 연결. 제공자가 `email_verified=False`(카카오 미인증 이메일 등)면 계정 탈취 가능 → verified일 때만 연결.
8. **JWT 블랙리스트 미동작** — `BLACKLIST_AFTER_ROTATION=True`지만 `rest_framework_simplejwt.token_blacklist` 미설치 → 로그아웃/rotation 무효. 앱 추가+migrate, 프론트 `logout`에서 서버 `/accounts/logout/` 호출.
9. **운영 설정 기본값** — `SECRET_KEY`/`DEBUG=True`/`ALLOWED_HOSTS=*`/`CORS_ALLOW_ALL_ORIGINS=True`/`GOOGLE_CLIENT_ID` 하드코딩 기본값. 운영에서 env 미설정 시 기동 실패하도록 변경, `LoginView`의 `print(request.data)`(비밀번호 로그 출력) 제거.
10. **Rate limiting 부재** — login, register, check-email(이메일 존재 여부 enumeration), resend-verification, share 조회에 DRF throttle 적용.

## P1 — API 누락/불일치 (프론트가 호출하는데 500/404)
`calendars/urls.py`가 존재하지 않는 action에 매핑 → 호출 시 500.
11. `leave` (POST `/calendars/<id>/leave/`) 구현 — 소유자 불가, 멤버 삭제.
12. `stats` (GET `/calendars/<id>/stats/`) 구현 — `CalendarStatsSerializer` 이미 존재.
13. `reset_tags` (POST `/calendars/<id>/tags/reset/`) 구현 — signals의 기본 태그 로직 재사용.
14. 멤버 관리: `remove_member`, `change_role` 구현. **URL `<int:user_id>` → `<uuid:user_id>`** (User PK가 UUID).
15. 초대: `invite`, `invitations`, `cancel_invitation` 구현 + 주석 처리된 `invitations/received|accept|decline` 활성화(`InvitationViewSet`). 템플릿 `calendars/invitation_email.html` 없음 → 추가. 이메일 발송은 `fail_silently=False`라 SMTP 실패 시 500 → 처리.
16. 초대 정보 조회 API(`getInvitationInfo`) 추가 — `JoinCalendar.tsx`에서 주석 처리된 상태.
17. `/calendars/<calendar_id>/events/` 버그 — URL kwarg를 쓰지 않고 `query_params['calendar_id']`를 읽어 항상 400. `CalendarDetail.tsx`가 사용 중.
18. `update_tags` — 입력 검증 없음(`UpdateTagsSerializer` 미사용), `unique_together(calendar,color)` 충돌 시 IntegrityError 500. 트랜잭션 + 검증.
19. `join_by_link` 동시 요청 시 IntegrityError 500 → `get_or_create`.
20. 체크리스트 item 액션(`update_item`/`delete_item`/`toggle_item`)을 `/checklists/<id>/items/<item_id>/` 형태 REST 리소스로 정리; `delete_item`은 204에 body 반환 중.
21. 비밀번호 재설정(분실) API 없음; 미인증(`is_verified=False`) 사용자 제한 정책 없음.

## P1 — 성능
22. **이벤트 기간 조회 필터** — `CalendarContext.fetchEvents`가 `getEvents()`로 전체 이벤트를 받아 클라이언트 필터링. `calendar_id`, `start`, `end` 쿼리 필터 추가(django-filter) + 프론트 월/주 범위 요청.
23. **N+1 쿼리** — `CalendarSerializer`(members/tags/count×N), `EventSerializer`(`can_edit`/`can_delete`가 이벤트마다 쿼리), `checklist stats`(루프 내 count). `select_related/prefetch_related/annotate`, 권한 계산을 캘린더 단위로 캐싱.
24. Redis 캐시 설정만 있고 사용처 없음 → 공휴일 조회 캐싱에 적용하거나 settings에서 Redis 의존 제거.
25. 목록 API 페이지네이션 정책 결정(현재 전부 off).

## P2 — 애플리케이션 아키텍처(AA)
26. **권한 로직 일원화** — 뷰마다 `if not calendar.is_admin(...)` 반복 → `calendars/permissions.py`에 `IsCalendarMember`, `IsCalendarAdmin`, `IsEventOwnerOrAdmin` DRF permission 클래스. `can_edit_event`처럼 이름이 의미와 어긋난 메서드 정리.
27. **URL 라우팅 정리** — 수동 `as_view({...})` 매핑 대신 `@action(url_path=...)` + router로 통일(또는 drf-nested-routers로 `/calendars/<id>/members|tags|invitations/`). 수동 매핑이 미구현 action을 가리키는 문제 재발 방지.
28. **서비스 레이어 분리** — 초대/참여/역할변경/이메일 발송을 `services.py`로 이동, 뷰는 얇게. 중복된 `_send_verification_email`(Register/Resend 두 벌) 통합.
29. **오너 모델 이중화 정리** — owner가 `Calendar.owner`에만 있고 `CalendarMember`엔 없어 모든 쿼리가 `Q(owner)|Q(members)` + `distinct()`. 생성 시 owner도 `CalendarMember(role='owner'/'admin')`로 넣어 단일 경로로.
30. **에러 응답 포맷 통일** — `{'error': ...}` / DRF 기본 `{'detail': ...}` / 필드 에러 혼재 → custom exception handler로 `{code, message, details}` 통일.
31. **API 문서화/버저닝** — drf-spectacular로 OpenAPI 스키마 + Swagger, `/api/v1/` 프리픽스. 스키마로 web/mobile TS 타입 자동 생성 검토(현재 `web/src/types`, `mobile/src/types` 수동 중복).
32. 비동기 작업 — 메일 발송/공휴일 동기화(`sync_holidays`)를 Celery(또는 cron) 작업으로.
33. 빈 `api` 앱 제거 또는 용도 정의; 미사용 serializer(`CreateEventSerializer`, `UpdateEventSerializer` — 존재하지 않는 `color` 필드 참조) 삭제.
34. 신규 기능 후보: 반복 일정(RRULE), 알림/리마인더, 이벤트 검색, 실시간 동기화(WebSocket/Channels — 공유 캘린더 특성상), iCal export/구독.

## P2 — Web 클라이언트
35. `api.ts` 토큰 갱신: rotation으로 내려오는 새 `refresh` 미저장, 동시 401 시 refresh 경쟁 → 단일 refresh promise 큐잉.
36. `getCalendarByShareToken`이 base URL 로직을 복제(그리고 dev 조건 없이 `:8000` 강제) → `getApiBaseUrl` 공용 함수로. 운영(nginx 동일 origin) 고려해 상대경로 `/api` 기본값.
37. 과도한 `console.log`(토큰 출력 포함) 제거, `alert` 기반 에러 처리 → 공통 토스트.
38. 서버 상태 관리 react-query(TanStack Query) 도입 검토 — Context 내 수동 로딩/캐시 대체.

## P3 — 품질/인프라
39. **테스트 전무** — `calendars/tests.py`, `accounts/tests.py` 비어 있음. 최소: P0 권한 케이스, 공유 링크 참여, 소셜 로그인(mock) API 테스트. CI(Jenkinsfile)에 `manage.py test` + `npm test` 추가.
40. 배포: `nginx/default.conf`(prefix strip)와 `deploy/nginx.conf`(그대로 전달) 불일치 → 구버전 정리. README의 `docker-compose.dev.yml` 부재. `deploy/aws-dev/` 미커밋 상태 정리.
41. `backend/media/calendar_images/*.jpg`가 git에 커밋됨 → 제거 + .gitignore. 운영 media는 S3 등 외부 스토리지.
42. 업로드 이미지 크기/타입 제한, `color` 필드 hex 검증.
43. 로깅/모니터링(구조화 로그, Sentry), `/health` 엔드포인트.

## 추가 — 사용 흐름 분석에서 발견 (`USER_FLOW.md`)
44. **삭제가 서버에 반영 안 됨** — `contexts/CalendarContext.tsx`의 `deleteEvent`/`deleteCalendar`가 로컬 state만 수정하고 `calendarAPI.deleteEvent`/`deleteCalendar`를 호출하지 않음 → 새로고침 시 복구됨. 캘린더 삭제 UI(`CalendarLeftSide`의 `onDeleteCalendar`)도 미연결.
45. **ProfileWidget 죽은 메뉴** — `/events/create`, `/invitations`, `/notifications`, `/settings` 라우트 없음 → 404. 라우트 추가 또는 메뉴 제거 (`components/Common/ProfileWidget.tsx`, `InviteCalendarPage`에서 사용).
46. **미연결 컴포넌트** — `TagSettingsModal`(태그 편집), `ChecklistDashboard`(달성률 통계)가 어디에서도 import되지 않음. 화면 진입점 추가 또는 삭제.
