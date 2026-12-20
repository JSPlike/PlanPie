# PlanPie 사용 프로세스 흐름도

웹 클라이언트(`web/src`)의 라우팅·화면 코드를 기준으로 그린 사용자 흐름입니다. (기준: 2026-12-16, branch `dev_ssm`)

**범례**
- 🔓 로그인 없이 접근 가능한 공개 화면
- 빨간 노드 ⚠️ = 코드상 끊긴 경로. `T-0xx`는 [`backlog`](../tasks/backlog.md)의 작업 ID
- 회색 노드 = 컴포넌트는 있지만 화면에 연결되지 않음

---

## 1. 전체 진입 흐름 (인증 → 캘린더 진입)

근거: `routes/AppRoutes.tsx`, `components/Common/PrivateRoute.tsx`, `pages/Auth/*`

```mermaid
flowchart TD
    A([앱 접속]) --> B{로그인 상태?<br/>access_token}
    B -- 아니오 --> L["🔓 /login<br/>이메일 로그인"]
    B -- 예 --> R["/ 또는 /calendars"]

    L -- 계정 없음 --> REG["🔓 /register<br/>2단계 가입 폼"]
    L -- 소셜 --> SOC["Google / Kakao 로그인<br/>POST /accounts/social-login/"]
    L -- 로그인 성공 --> RD{redirect 쿼리?}
    SOC --> RD
    RD -- 있음 --> RDP["원래 경로로 복귀<br/>예: 공유 링크 참여 화면"]
    RD -- 없음 --> R

    REG -- 가입 완료 --> VE["🔓 /verify-email<br/>메일 인증 안내"]
    VE -- 메일 링크 클릭 --> VOK["인증 완료"] --> L
    VE -- 재발송 --> VE

    R --> CHK["PrivateRoute<br/>GET /calendars/check_calendars/"]
    CHK -- 캘린더 0개 --> CC["캘린더 생성 화면 강제<br/>이름·유형·색·이미지"]
    CC -- "생성 완료 · 기본 태그 10개 자동 생성" --> MAIN
    CHK -- 1개 이상 --> MAIN[["메인 캘린더 화면<br/>CalendarView"]]
```

---

## 2. 메인 캘린더 사용 흐름

근거: `pages/Calendar/CalendarView.tsx`, `components/Calendar/CalendarHeader|LeftSide|RightSide|Grid*.tsx`, `contexts/CalendarContext.tsx`

```mermaid
flowchart TD
    MAIN[["메인 캘린더 화면"]] --> HDR & LEFT & GRID & RIGHT

    subgraph HDR["상단 헤더"]
        H1["오늘 / 이전 / 다음"]
        H2{"뷰 전환"}
        H2 --> VM["월 뷰<br/>공휴일 표시"]
        H2 --> VW["주 뷰<br/>시간 슬롯"]
        H2 --> VD["일 뷰<br/>시간 슬롯 + 체크리스트"]
        H3["프로필 메뉴"] --> PRF["/profile"]
        H3 --> LO["로그아웃 → /login"]
    end

    subgraph LEFT["왼쪽 패널"]
        L1["내 캘린더 목록"] --> L2["캘린더 표시/숨김 토글"]
        L3["+ 캘린더 추가"] --> L4["/calendars/create"]
        L5["캘린더 삭제 버튼 없음<br/>삭제 시 API 미호출"]:::broken
    end

    subgraph GRID["캘린더 그리드"]
        G1["날짜·시간칸 클릭"]
        G2["일정 클릭"]
    end

    subgraph RIGHT["오른쪽 패널"]
        NEW["새 일정 작성<br/>제목·시작/종료·종일·태그"] -- 저장 --> SAVE["POST /events/"]
        DET["일정 상세"] -- 수정 --> EDIT["PATCH /events/:id/"]
        DET -- "삭제 (can_delete일 때)" --> DEL["⚠️ 화면에서만 제거<br/>DELETE API 미호출<br/>새로고침 시 다시 나타남"]:::broken
        MEM["멤버 목록<br/>MemberListSection"]
        MEM -- 관리자 --> SHR["공유 링크 조회/재생성<br/>ShareLinkSection"]
        MEM -. 미구현 .-> MEMX["⚠️ 멤버 제거·역할 변경<br/>T-014"]:::broken
    end

    G1 --> NEW
    G2 --> DET
    VD --> CL["체크리스트<br/>항목 추가·완료 토글·수정·삭제"]

    TAGS["TagSettingsModal<br/>태그 이름·색 편집"]:::unused
    DASH["ChecklistDashboard<br/>주/월 달성률"]:::unused

    classDef broken fill:#ffe3e3,stroke:#e03131,color:#c92a2a
    classDef unused fill:#f1f3f5,stroke:#adb5bd,color:#868e96,stroke-dasharray:4 3
```

---

## 3. 캘린더 공유 · 참여 흐름

근거: `components/Calendar/ShareLinkSection.tsx`, `pages/Calendar/InviteCalendarPage.tsx`, `pages/Calendar/JoinCalendar.tsx`

```mermaid
flowchart TD
    subgraph OWN["캘린더 관리자"]
        S1["멤버 패널 → 공유 링크 복사<br/>GET /calendars/:id/share_link/"] --> S2["링크 전달<br/>메신저 등"]
        S1 -. 필요 시 .-> S3["링크 재생성<br/>이전 링크 무효화"]
        S4["⚠️ 이메일 초대 발송<br/>POST /calendars/:id/invite/ 미구현 T-015"]:::broken
    end

    S2 --> J1["🔓 /calendar/join/:token<br/>GET /calendars/share/"]
    J1 -- 토큰 무효 --> JE["오류: 유효하지 않은 링크"]
    J1 -- 유효 --> J2["캘린더 미리보기"] --> J3{로그인 상태?}
    J3 -- 아니오 --> J4["/login?redirect=…&autoJoin=true"] --> J5["로그인 후 복귀 → 자동 참여"]
    J3 -- 예 --> J6["참여 버튼"]
    J5 & J6 --> J7["POST /calendars/join/"]
    J7 -- 이미 멤버/소유자 --> JE2["오류 메시지"]
    J7 -- 성공 --> J8[["/calendars 메인 화면<br/>공유 캘린더 표시"]]

    S4 -.-> I1["⚠️ /calendar/invitation/:token<br/>초대 정보 조회·수락 API 없음 T-015 T-016"]:::broken

    J2 -. 화면 메뉴 .-> PW["⚠️ ProfileWidget 메뉴<br/>/events/create, /invitations,<br/>/notifications, /settings → 404"]:::broken

    classDef broken fill:#ffe3e3,stroke:#e03131,color:#c92a2a
```

---

## 4. 프로필 · 계정 · 기타 화면

근거: `pages/Profile/ProfileDetail.tsx`, `components/Profile/ProfileEditModal.tsx`, `pages/Calendar/CalendarDetail.tsx`

```mermaid
flowchart TD
    P0["헤더 프로필 메뉴"] --> P1["/profile 프로필 상세"]
    P1 --> P2["프로필 수정 모달<br/>이름·사진·상태메시지·생일 공개<br/>PATCH /accounts/user/"]
    P0 --> P3["로그아웃<br/>localStorage 토큰 삭제 → /login"]
    P3 -. 서버 미호출 .-> P4["⚠️ refresh 토큰 무효화 안 됨 T-008"]:::broken

    D1["/calendars/:id 캘린더 상세"] --> D2["⚠️ 일정 조회 항상 400 T-017"]:::broken
    X1["⚠️ 캘린더 나가기·통계·태그 초기화<br/>API 미구현 T-011 T-012 T-013"]:::broken

    classDef broken fill:#ffe3e3,stroke:#e03131,color:#c92a2a
```

---

## 흐름상 끊긴 지점 요약

| 위치 | 증상 | TODO |
|---|---|---|
| 일정 삭제 | `CalendarContext.deleteEvent`가 로컬 state만 수정, API 미호출 | T-044 |
| 캘린더 삭제 | UI 버튼 없음 + `deleteCalendar`도 로컬 state만 수정 | T-044 |
| 멤버 관리 / 나가기 / 통계 / 태그 초기화 | 백엔드 action 미구현 → 500 | T-011~T-014 |
| 이메일 초대 | 발송·수락·조회 API 및 메일 템플릿 없음 | T-015, T-016 |
| `/calendars/:id` | 일정 조회 항상 400 | T-017 |
| ProfileWidget 메뉴 | 존재하지 않는 라우트 4개 → 404 | T-045 |
| 태그 설정 / 체크리스트 통계 | 컴포넌트만 있고 화면 미연결 | T-046 |
| 로그아웃 | 서버 로그아웃 미호출 | T-008 |
