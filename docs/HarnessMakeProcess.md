# 하네스 구축 과정 (Harness Make Process)

PlanPie에서 어떤 AI 에이전트·모델을 쓰든 같은 규칙과 같은 검증으로 작업하기 위한 하네스 구성 기록.
설계 원칙: 규칙은 `AGENTS.md` + `docs/`에만, 자동화는 `scripts/` + git hook으로, 도구 전용 설정 파일은 만들지 않는다 ([ADR-0001](./decisions/0001-agent-neutral-harness.md)).

---

## 1. 파일 목록

### 1-1. 진입점
| 파일 | 역할 | 핵심 내용 |
|---|---|---|
| `AGENTS.md` | 모든 에이전트·사람 공통 규칙 원본 | 원칙, 시작 전 읽을 문서, 절대 규칙, 명령어, 아키텍처 요약, 문서 지도 |

### 1-2. 실행 스크립트 (강제 수단)
| 파일 | 역할 | 핵심 내용 |
|---|---|---|
| `scripts/verify.sh` | **완료 판정 기준** | Django check → migration 누락 검사 → backend 테스트 → tsc → jest (→ 선택: 빌드). 단계별 PASS/FAIL/WARN 요약, 종료코드 0/1 |
| `scripts/guard.sh` | 보호 규칙 검사 | main 직접 커밋, 기존 migration 수정, `.env` 커밋, 시크릿 패턴 차단 |
| `scripts/smoke_api.sh` | API 시나리오 테스트 | 가입 → 로그인 → 캘린더 → 일정 → 공유 링크 → 참여 → 공휴일 (실행 중인 로컬 서버 대상) |
| `.githooks/pre-commit` | 커밋 시 자동 검사 | `guard.sh` 실행 (`git config core.hooksPath .githooks`로 등록) |
| `Makefile` | (선택) 단축 명령 | `make verify` 등 → scripts 호출. Windows Git Bash엔 make가 없어 필수 아님 |

### 1-3. 운영 문서 (`docs/harness/`)
| 파일 | 역할 | 핵심 내용 |
|---|---|---|
| `workflow.md` | 작업 방식 | 7단계 작업 루프, 작업 크기 기준, Done 정의, 멈춤 규칙, 세션 종료 보고 형식 |
| `verification.md` | 검증 설명 | 단계별 의미, 사전 조건(DB 등), UI 수동 확인, 실패 해석표, 기준선 다루기 |
| `guardrails.md` | 금지선 | 금지 행동, 사람 승인 필요 행동, 백엔드·프론트 보안 체크리스트 |
| `environment.md` | 실행 환경 | 처음 실행 절차, settings 모듈 3종, 환경 변수 표, Windows 주의점, 데이터 준비 |

### 1-4. 작업 상태 (세션이 바뀌어도 이어가기)
| 파일 | 역할 | 핵심 내용 |
|---|---|---|
| `docs/tasks/backlog.md` | 작업 목록 | T-001~T-048, 우선순위(P0~P3)·상태·관련 파일·완료 조건 |
| `docs/tasks/_template.md` | 작업 명세 양식 | 목표/배경/범위/변경 파일/테스트 계획/완료 체크/위험 |
| `docs/progress.md` | 인수인계 로그 | 세션별 결과·검증 결과·남은 일. 맨 위 항목에 **검증 기준선** |
| `docs/decisions/0000-template.md` | ADR 양식 | 상황/결정/대안/결과 |
| `docs/decisions/0001-agent-neutral-harness.md` | 첫 결정 기록 | AGENTS.md 단일 원본 채택 이유 |

### 1-5. 시스템 지식 (`docs/architecture/`)
| 파일 | 역할 | 핵심 내용 |
|---|---|---|
| `overview.md` | 구성도·흐름 | 시스템 구성도, 요청 흐름, JWT 인증 시퀀스 |
| `domain-model.md` | **권한 기준 문서** | 모델 관계도(ERD), 역할 정의, 권한 매트릭스(정책 vs 현재 코드), 권한 플래그 |
| `api-contract.md` | API 계약표 | 전체 엔드포인트의 권한·프론트 함수·구현 상태(✅/🐛/⚠️), 공통 응답 규칙 |

### 1-6. 코딩 규칙 (`docs/conventions/`)
| 파일 | 역할 | 핵심 내용 |
|---|---|---|
| `backend.md` | Django/DRF 규칙 | 권한 검사 위치, 뷰/서비스 분리, serializer, 응답·에러, 쿼리, 테스트 이름 규칙 |
| `frontend.md` | React/TS 규칙 | services 경유 API 호출, "API 성공 후 state 갱신", 타입, 토스트, 로그 금지 |
| `git.md` | Git 규칙 | 브랜치, 커밋 메시지 `type(T-0xx): 요약`, PR 절차, main 반영 방법 |

### 1-7. 기타 문서 · GitHub
| 파일 | 역할 |
|---|---|
| `docs/product/user-flow.md` | 사용자 화면 흐름도 (구 `docs/USER_FLOW.md`) |
| `docs/setup/README.md` + SETUP 문서 5개 | 외부 연동 설정 가이드 (구 루트 `*_SETUP.md` 등) |
| `.github/pull_request_template.md` | PR 체크리스트 (Done 정의 기반) |
| `.github/workflows/ci.yml.disabled` | PR마다 verify.sh 실행하는 CI (활성화 시 `ci.yml`로 이름 변경) |

### 1-8. 만들지 않는 파일
`CLAUDE.md`, `GEMINI.md`, `.claude/`, `.cursor/`, `.github/copilot-instructions.md` 등 특정 에이전트 전용 설정. `AGENTS.md`를 자동으로 읽지 않는 도구는 세션 시작 시 "AGENTS.md를 읽고 따르라"고 지시한다.

---

## 2. 파일 작성 순서

원칙: **검증 수단 → 작업 방식 → 작업 상태 → 지식 → 규칙 → 마무리.** 검증 수단이 없으면 에이전트가 "완료"를 확인할 방법이 없으므로 가장 먼저 만든다.

### 1단계 — 검증 수단
| 순서 | 파일 | 작성 내용 |
|---|---|---|
| 1 | `scripts/verify.sh` | backend(check, migration 검사, test)와 web(tsc, jest) 단계를 실행하고 종료코드로 판정. Windows venv 경로 자동 탐지, `PYTHONIOENCODING=utf-8`, axios ESM 변환 옵션, 테스트 0개 경고 |
| 2 | `docs/harness/verification.md` | 각 단계가 막는 것, 사전 조건, 실패 해석표, 기준선 규칙 |
| — | 기준선 측정 | verify.sh를 실제로 실행해 현재 결과를 기록 (→ 3단계 progress.md) |

**완료 기준**: `bash scripts/verify.sh` 한 줄로 전체 검사가 돌고 종료코드로 결과가 나온다.

### 2단계 — 작업 방식과 금지선
| 순서 | 파일 | 작성 내용 |
|---|---|---|
| 3 | `docs/harness/workflow.md` | 작업 루프 7단계, Done 정의, 멈춤 규칙(3회 실패·범위 초과·승인 필요 시 중단) |
| 4 | `docs/harness/guardrails.md` | 금지 / 승인 필요 / 보안 체크리스트. 스크립트로 막는 항목에 🔒 표시 |
| 5 | `scripts/guard.sh` + `.githooks/pre-commit` | 🔒 항목을 커밋 단계에서 자동 차단. 임시 저장소에서 차단·통과 동작 확인 |

### 3단계 — 작업 상태
| 순서 | 파일 | 작성 내용 |
|---|---|---|
| 6 | `docs/tasks/backlog.md` | 기존 TODO 항목을 ID가 붙은 표로 옮김 (번호 유지: TODO #1 → T-001). 기준선 측정에서 발견한 문제(T-047, T-048) 추가 |
| 7 | `docs/tasks/_template.md` | 작업 명세 양식 |
| 8 | `docs/progress.md` | 기록 형식 + 첫 항목(하네스 구축, 검증 기준선, 남은 일) |

**완료 기준**: 새 세션에서 "다음 작업 해줘" 한마디로 에이전트가 할 일을 고를 수 있다.

### 4단계 — 시스템 지식
| 순서 | 파일 | 작성 내용 |
|---|---|---|
| 9 | `docs/architecture/domain-model.md` | 권한 매트릭스(역할 × 행동, 정책 vs 현재 코드) — P0 권한 버그 수정의 기준 |
| 10 | `docs/architecture/api-contract.md` | 엔드포인트별 권한·프론트 함수·구현 상태 |
| 11 | `docs/architecture/overview.md` | 구성도, 요청 흐름, JWT 흐름 |
| 12 | `docs/harness/environment.md` | 실행 절차, settings, 환경 변수, Windows 주의점 |

### 5단계 — 코딩 규칙
| 순서 | 파일 | 작성 내용 |
|---|---|---|
| 13 | `docs/conventions/backend.md` | 기존 버그(T-001 등)의 원인을 막는 규칙 위주 |
| 14 | `docs/conventions/frontend.md` | 〃 (T-044 등) |
| 15 | `docs/conventions/git.md` | 브랜치·커밋·PR 규칙 |

### 6단계 — 마무리
| 순서 | 파일 | 작성 내용 |
|---|---|---|
| 16 | `docs/decisions/0000-template.md`, `0001-agent-neutral-harness.md` | ADR 양식과 첫 결정 |
| 17 | `.github/pull_request_template.md`, `.github/workflows/ci.yml.disabled` | PR 체크리스트, CI(비활성) |
| 18 | `scripts/smoke_api.sh`, `Makefile` | API 시나리오 테스트, 선택용 단축 명령 |
| 19 | 문서 이동 | `TODO.md` → backlog, `USER_FLOW.md` → `docs/product/`, SETUP 문서 → `docs/setup/` (+ `docs/setup/README.md`) |
| 20 | `AGENTS.md` 갱신 | "작성 예정" 표시 제거, 스크립트 명령 추가, 문서 지도를 실제 경로로 수정 |

### 구축 후 남은 일 (사람이 할 일)
1. 각자 PC에서 `git config core.hooksPath .githooks` 1회 실행
2. 검증 기준선의 실패 2건 해결: 로컬 DB 접속 확인 또는 T-048, `App.test.tsx` 교체(T-047)
3. 테스트가 쌓이면(T-039) `ci.yml.disabled` → `ci.yml`로 CI 활성화
4. 서로 다른 에이전트 2개로 "AGENTS.md를 읽고 backlog의 다음 작업을 진행해" 드라이런 → 같은 흐름(선택 → 테스트 → 구현 → verify → progress 기록)으로 움직이는지 확인
