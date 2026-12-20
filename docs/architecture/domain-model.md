# Domain Model — 모델 관계와 권한 매트릭스

권한 관련 코드를 수정할 때 **기준이 되는 문서**. 표의 "정책"이 의도한 동작이고, 코드가 다르면 ⚠️와 backlog ID를 붙인다. 정책을 바꾸는 것은 사람 승인이 필요하다.

## 1. 모델 관계
```mermaid
erDiagram
    User ||--o{ Calendar : "owner"
    User ||--o{ CalendarMember : "memberships"
    Calendar ||--o{ CalendarMember : "members"
    Calendar ||--o{ CalendarTag : "tags (기본 10개 자동 생성)"
    Calendar ||--o{ Event : "events"
    CalendarTag |o--o{ Event : "tag (SET_NULL)"
    User |o--o{ Event : "created_by (SET_NULL)"
    Calendar ||--o{ CalendarInvitation : "invitations"
    Calendar ||--o{ Checklist : "checklists (캘린더+날짜 unique)"
    Checklist ||--o{ ChecklistItem : "items"
    User ||--o{ SocialAccount : "social_accounts"
```
- `User` PK는 UUID, 로그인 ID는 `email` (username으로도 로그인 가능).
- `Calendar.owner`는 `CalendarMember`에 포함되지 않는다 → 멤버십 조회는 항상 `owner == user OR members.user == user` (T-029에서 통합 검토).
- `CalendarTag`는 (calendar, color) unique. `CalendarMember`는 (calendar, user) unique. `Holiday`는 독립 테이블.

## 2. 역할 정의
| 역할 | 정의 | 판정 코드 |
|---|---|---|
| owner | 캘린더를 만든 사람 (`Calendar.owner`) | `calendar.owner == user` |
| admin | owner 또는 `CalendarMember.role == 'admin'` | `Calendar.is_admin(user)` |
| member | `CalendarMember.role == 'member'` | `Calendar.can_edit_event(user)` (owner/모든 멤버 True) |
| 비회원 | 로그인했지만 해당 캘린더 멤버가 아님 | — |
| 비로그인 | 인증 토큰 없음 | — |

## 3. 권한 매트릭스
✅ 허용 · ❌ 거부 · ⚠️ 정책과 현재 코드가 다름

| 행동 | owner | admin | member | 비회원 | 비로그인 | 현재 코드 |
|---|---|---|---|---|---|---|
| 캘린더 목록·상세 조회 | ✅ | ✅ | ✅ | ❌ | ❌ | 일치 (queryset 필터) |
| 캘린더 생성 | — | — | — | ✅(로그인) | ❌ | 일치 |
| 캘린더 수정 | ✅ | ✅ | ❌ | ❌ | ❌ | ⚠️ member도 가능 — T-002 |
| 캘린더 삭제 | ✅ | ✅ | ❌ | ❌ | ❌ | ⚠️ member도 가능 — T-002 |
| 캘린더 나가기 | ❌ | ✅ | ✅ | — | — | ⚠️ 미구현 — T-011 |
| 일정 조회 | ✅ | ✅ | ✅ | ❌ | ❌ | 일치 |
| 일정 생성 | ✅ | ✅ | ✅ | ❌ | ❌ | ⚠️ 비회원도 가능 — T-001 |
| 일정 수정 | ✅ | ✅ | ✅ | ❌ | ❌ | ⚠️ 다른 캘린더로 이동 가능 — T-003 |
| 일정 삭제 | ✅ | ✅ | 작성자만 | ❌ | ❌ | ⚠️ 모든 member 가능 — T-003 |
| 태그 조회 | ✅ | ✅ | ✅ | ❌ | ❌ | 일치 |
| 태그 수정·초기화 | ✅ | ✅ | ❌ | ❌ | ❌ | 수정 일치 / 초기화 ⚠️ 미구현 — T-013 |
| 멤버 목록 조회 | ✅ | ✅ | ✅ | ❌ | ❌ | 일치 |
| 멤버 제거·역할 변경 | ✅ | ✅ (owner 대상 불가) | ❌ | ❌ | ❌ | ⚠️ 미구현 — T-014 |
| 이메일 초대 발송·취소 | ✅ | ✅ | ❌ | ❌ | ❌ | ⚠️ 미구현 — T-015 |
| 공유 링크 조회·재생성 | ✅ | ✅ | ❌ | ❌ | ❌ | 일치 |
| 공유 토큰으로 미리보기 | ✅ | ✅ | ✅ | ✅ | ✅ (최소 정보만) | ⚠️ 이메일·토큰 노출 — T-006 |
| 공유 링크로 참여 | — | — | — | ✅ | ❌ (로그인 후) | 일치 |
| 체크리스트 조회·생성·수정·삭제 | ✅ | ✅ | ✅ | ❌ | ❌ | ⚠️ 비회원 생성 가능 — T-004 |
| 공휴일 조회 | ✅ | ✅ | ✅ | ✅ | ✅ | 일치 |
| 내 프로필 수정 | 본인 | 본인 | 본인 | 본인 | ❌ | ⚠️ `email`·`is_verified` 변경 가능 — T-005 |

## 4. 서버가 계산해 프론트에 내려주는 권한 플래그
프론트는 아래 값으로 버튼 노출을 결정한다. **서버의 실제 검사와 반드시 같은 규칙이어야 한다.**

| 플래그 | 위치 | 규칙 |
|---|---|---|
| `is_admin` | CalendarSerializer | `Calendar.is_admin` |
| `can_delete` | CalendarSerializer | `Calendar.can_delete` (= admin) |
| `can_leave` | CalendarSerializer | owner가 아니고 멤버 |
| `can_edit` | EventSerializer, ChecklistSerializer | 캘린더 멤버 |
| `can_delete` | EventSerializer | 작성자 또는 admin |
