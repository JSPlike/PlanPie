# Architecture Overview — 구성과 흐름

구성 요소별 파일 위치와 설정은 `AGENTS.md` §5~8에 있다. 이 문서는 **구성도와 흐름**만 다룬다.

## 1. 구성도
```mermaid
flowchart LR
    subgraph Client
        W["Web (React + TS, CRA)<br/>web/"]
        M["Mobile (React Native)<br/>mobile/ — 초기 단계"]
    end
    subgraph Server["EC2 dev (deploy/docker-compose.yml)"]
        N["nginx<br/>React 빌드 서빙 + /api, /admin 프록시"]
        B["backend<br/>Django + DRF + Gunicorn"]
        P[("PostgreSQL 16")]
        R[("Redis 7<br/>캐시 — 현재 사용처 없음")]
    end
    G["Google / Kakao<br/>OAuth"]
    D["공공데이터포털<br/>공휴일 API"]
    S["SMTP<br/>인증·초대 메일"]

    W -->|HTTPS /api| N --> B
    M -.->|/api| N
    B --> P
    B -.-> R
    B -->|토큰 검증| G
    B -->|sync_holidays 명령| D
    B --> S
```
로컬 개발에서는 nginx 없이 web(`:3000`)이 backend(`:8000/api`)를 직접 호출한다.

## 2. 요청 흐름 (일반 API)
1. 웹 axios 인스턴스(`services/api.ts`)가 `localStorage.access_token`을 `Authorization` 헤더에 붙인다.
2. nginx가 `/api/*`를 경로 그대로 backend로 전달한다(`deploy/nginx.conf`).
3. DRF `JWTAuthentication` → 기본 권한 `IsAuthenticated` → ViewSet의 `get_queryset()`이 사용자가 속한 캘린더로 필터링 → serializer가 권한 플래그를 계산해 응답한다.

## 3. 인증 흐름 (JWT)
```mermaid
sequenceDiagram
    participant U as 사용자(Web)
    participant A as Django API
    U->>A: POST /accounts/login/ (email, password)
    A-->>U: access(1h) + refresh(7d)
    Note over U: localStorage에 저장
    U->>A: API 요청 + Bearer access
    A-->>U: 401 (access 만료)
    U->>A: POST /accounts/token/refresh/ (refresh)
    A-->>U: 새 access (+ rotation으로 새 refresh — 현재 미저장, T-035)
    U->>A: 원래 요청 재시도
    Note over U,A: refresh도 실패하면 토큰 삭제 후 /login 이동
    U->>U: 로그아웃 = localStorage 삭제만 (서버 무효화 없음, T-008)
```
- 소셜 로그인: 프론트가 Google ID 토큰 / Kakao access token을 받아 `POST /accounts/social-login/` → 서버가 제공자에게 검증 → 같은 JWT 쌍 발급.
- 회원가입 직후에도 토큰이 발급되며, 이메일 인증(`is_verified`)은 현재 기능 제한에 쓰이지 않는다.

## 4. 주요 사용자 흐름
화면 단위의 흐름과 끊긴 경로는 `docs/product/user-flow.md`.
