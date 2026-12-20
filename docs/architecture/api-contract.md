# API Contract — 엔드포인트 계약표

- Base: `/api` (프론트 base URL 결정 방식은 `AGENTS.md` §7)
- 인증: 기본 `Authorization: Bearer <access>`. "공개"는 토큰이 필요 없음.
- 권한의 상세 규칙은 `domain-model.md` §3. 상태: ✅ 동작 · 🐛 버그 · ⚠️ 미구현(호출 시 500/404)
- API를 바꾸면 이 표를 같은 커밋에서 갱신한다. 경로·응답 형식 변경은 승인 필요(guardrails §2).

## 1. 인증 / 계정 (`accounts/urls.py`)
| 메서드 | 경로 | 권한 | 프론트 함수 (`services/api.ts`) | 상태 |
|---|---|---|---|---|
| POST | `/accounts/register/` | 공개 | `authAPI.register` | ✅ (인증 메일 발송, 토큰 즉시 발급) |
| POST | `/accounts/login/` | 공개 | `authAPI.login` | 🐛 비밀번호 print — T-009 |
| POST | `/accounts/social-login/` | 공개 | `authAPI.socialLogin` | 🐛 미인증 이메일 연결 — T-007 |
| POST | `/accounts/logout/` | 로그인 | (호출 안 함) | 🐛 blacklist 미동작 — T-008 |
| GET | `/accounts/user/` (= `/accounts/profile/`) | 로그인 | `authAPI.getCurrentUser` | ✅ |
| PATCH | `/accounts/user/` | 로그인 | `authAPI.updateProfile` | 🐛 민감 필드 변경 가능 — T-005 |
| DELETE | `/accounts/user/` | 로그인 | — | ✅ (비밀번호 확인) |
| POST | `/accounts/password/change/` | 로그인 | — | ✅ |
| GET / DELETE | `/accounts/social-accounts/` | 로그인 | — | ✅ |
| POST | `/accounts/check-email/` | 공개 | — | ✅ (요청 제한 필요 — T-010) |
| POST | `/accounts/verify-email/` | 공개 | `authAPI.verifyEmail` | ✅ |
| POST | `/accounts/resend-verification/` | 공개 | `authAPI.resendVerificationEmail` | ✅ |
| POST | `/accounts/token/refresh/`, `/token/refresh/` | 공개 | 인터셉터 | ✅ (새 refresh 토큰 미저장 — T-035) |
| POST | `/token/`, `/token/verify/`, `/accounts/token/verify/` | 공개 | — | ✅ |

응답 `AuthResponse`: `{ user, access, refresh, message? }`

## 2. 캘린더 (`calendars/urls.py`, `CalendarViewSet`)
| 메서드 | 경로 | 권한(정책) | 프론트 함수 (`calendarApi.ts`) | 상태 |
|---|---|---|---|---|
| GET | `/calendars/` | 멤버 | `getCalendars` | ✅ |
| POST | `/calendars/` (multipart) | 로그인 | `createCalendar` | ✅ (기본 태그 10개 자동 생성) |
| GET | `/calendars/{id}/` | 멤버 | `getCalendar` | ✅ |
| PATCH | `/calendars/{id}/` | admin | `updateCalendar` | 🐛 member도 가능 — T-002 |
| DELETE | `/calendars/{id}/` | admin | `deleteCalendar` (UI에서 호출 안 함) | 🐛 T-002, T-044 |
| GET | `/calendars/check_calendars/` | 로그인 | `checkCalendars` | ✅ |
| GET | `/calendars/{id}/stats/` | 멤버 | `getCalendarStats` | ⚠️ T-012 |
| POST | `/calendars/{id}/leave/` | 멤버(owner 제외) | `leaveCalendar` | ⚠️ T-011 |
| GET | `/calendars/{id}/tags/` | 멤버 | `getCalendarTags` | ✅ |
| PUT | `/calendars/{id}/tags/` | admin | `updateCalendarTags` | 🐛 검증 없음 — T-018 |
| POST | `/calendars/{id}/tags/reset/` | admin | `resetCalendarTags` | ⚠️ T-013 |
| GET | `/calendars/{id}/members/` | 멤버 | `getMembers` | ✅ |
| DELETE | `/calendars/{id}/members/{user_id}/` | admin | `removeMember` | ⚠️ T-014 (URL이 int, 실제 ID는 UUID) |
| POST | `/calendars/{id}/change_role/` | admin | `changeRole` | ⚠️ T-014 |
| POST | `/calendars/{id}/invite/` | admin | `sendInvitations` | ⚠️ T-015 |
| GET | `/calendars/{id}/invitations/` | admin | `getSentInvitations` | ⚠️ T-015 |
| DELETE | `/calendars/{id}/invitations/{invitation_id}/` | admin | `cancelInvitation` | ⚠️ T-015 |
| GET / POST | `/calendars/invitations/received|accept|decline/` | 로그인 | `getReceivedInvitations` 등 | ⚠️ 경로 주석 처리 — T-015 |
| GET | `/calendars/{id}/share_link/` | admin | `getShareLink` | ✅ |
| POST | `/calendars/{id}/generate_share_link/` | admin | `generateShareLink` | ✅ (이전 링크 무효화) |
| GET | `/calendars/share/?share_token=` | 공개 | `getCalendarByShareToken` | 🐛 정보 과다 노출 — T-006 |
| POST | `/calendars/join/` `{share_token}` | 로그인 | `joinByShareLink` | ✅ (동시 요청 시 500 — T-019) |
| GET | `/calendars/{calendar_id}/events/` | 멤버 | `getCalendarEvents` | 🐛 항상 400 — T-017 |

## 3. 일정 (`EventViewSet`, router `/events/`)
| 메서드 | 경로 | 권한(정책) | 프론트 함수 | 상태 |
|---|---|---|---|---|
| GET | `/events/` | 멤버 캘린더의 일정 전부 | `getEvents` | ✅ (기간 필터 없음 — T-022) |
| POST | `/events/` | 해당 캘린더 멤버 | `createEvent` | 🐛 비회원도 가능 — T-001 |
| GET | `/events/{id}/` | 멤버 | `getEvent` | ✅ |
| PATCH | `/events/{id}/` | 멤버 | `updateEvent` | 🐛 캘린더 이동 가능 — T-003 |
| DELETE | `/events/{id}/` | 작성자 또는 admin | `deleteEvent` (UI에서 호출 안 함) | 🐛 T-003, T-044 |
| GET | `/events/calendar_events/?calendar_id=` | 멤버 | — | ✅ |

요청: `{ calendar, title, description?, location?, tag_id?, start_date, end_date, all_day? }`
응답 추가 필드: `calendar_name, tag(객체), color, created_by, can_edit, can_delete`

## 4. 체크리스트 (`ChecklistViewSet`, router `/checklists/`)
| 메서드 | 경로 | 권한(정책) | 프론트 함수 | 상태 |
|---|---|---|---|---|
| GET | `/checklists/by_date/?date=YYYY-MM-DD&calendar_id=` | 멤버 | `getChecklistByDate` | ✅ (없으면 `id: null` 빈 객체) |
| POST | `/checklists/` `{calendar, date}` | 멤버 | `createChecklist` | 🐛 비회원도 가능 — T-004 |
| GET / PATCH / DELETE | `/checklists/{id}/` | 멤버 | `getChecklist` 등 | ✅ |
| POST | `/checklists/{id}/add_item/` `{title, order?}` | 멤버 | `addChecklistItem` | ✅ |
| PUT | `/checklists/{id}/update_item/` `{item_id, ...}` | 멤버 | `updateChecklistItem` | ✅ |
| DELETE | `/checklists/{id}/delete_item/?item_id=` | 멤버 | `deleteChecklistItem` | ✅ (204에 본문 반환 — T-020) |
| PATCH | `/checklists/{id}/toggle_item/` `{item_id}` | 멤버 | `toggleChecklistItem` | ✅ |
| GET | `/checklists/stats/?calendar_id=&period=day|week|month` | 멤버 | `getChecklistStats` | ✅ (N+1 — T-023) |

## 5. 공휴일 (`HolidayViewSet`, 읽기 전용)
| 메서드 | 경로 | 권한 | 프론트 함수 | 상태 |
|---|---|---|---|---|
| GET | `/holidays/?start_date=&end_date=&year=&type=` | 공개 | `getHolidays` | ✅ |
| GET | `/holidays/{id}/` | 공개 | `getHoliday` | ✅ |

## 6. 공통 규칙 (현재 / 목표)
- 에러 응답: 현재 `{error: "..."}`, DRF 기본 `{detail: "..."}`, 필드 에러 `{field: [...]}`가 섞여 있음 → 목표 `{code, message, details}` (T-030). 바뀌기 전까지 새 코드는 `{error: "<한국어 메시지>"}` 형식을 따른다.
- 페이지네이션: 없음 (목록 전체 반환) — T-025.
- 날짜: ISO 8601, 서버 타임존 `Asia/Seoul`, `USE_TZ=True`.
