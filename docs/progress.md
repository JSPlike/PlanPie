# Progress Log

세션 간 인수인계 기록. **새 항목을 맨 위에 추가**하고, 기존 항목은 수정하지 않는다 (정정은 새 항목으로).

형식:

```
## YYYY-MM-DD — T-0xx <요약> (작성자/에이전트)
- 결과: done | blocked | partial
- 한 일:
- 검증: verify.sh 결과 (기준선 대비)
- 남은 일:
- 다음 세션이 알아야 할 것:
```

---

## 2026-12-20 — 하네스 구축 (ShinSangMin + AI 에이전트)

- 결과: done
- 한 일:
  - `AGENTS.md` 단일 규칙 원본 체계 확정 (ADR-0001), 도구별 설정 파일 제거
  - `scripts/verify.sh`, `guard.sh`, `smoke_api.sh`, `.githooks/pre-commit`, `Makefile`(선택) 작성
  - `docs/harness/*`, `docs/architecture/*`, `docs/conventions/*`, `docs/tasks/*`, `docs/decisions/*` 작성
  - `docs/TODO.md` → `docs/tasks/backlog.md`(T-001~T-048), `docs/USER_FLOW.md` → `docs/product/user-flow.md`, 루트 SETUP 문서 → `docs/setup/` 이동
  - 작성 순서와 파일 목록: `docs/HarnessMakeProcess.md`
- 검증 **기준선(baseline)** — 이후 작업은 이 기준선보다 나빠지면 안 된다:
  | 단계 | 결과 | 원인 / 후속 |
  |---|---|---|
  | backend: django check | PASS | |
  | backend: migration 누락 검사 | FAIL | 이 PC에서 DB 연결 실패(로컬 postgres 비밀번호가 settings_local 하드코딩 값과 다른 것으로 추정). 환경 문제 → T-048 |
  | backend: tests | PASS + WARN | 테스트 0개 → T-039 |
  | web: typecheck | PASS | |
  | web: tests | FAIL | `App.test.tsx`가 CRA 기본 예제 → T-047 |
  - `guard.sh`는 임시 저장소에서 차단 4종(main 커밋, migration 수정, .env, 시크릿)과 통과 1종(새 migration)을 확인함
- 남은 일:
  - 각자 PC에서 `git config core.hooksPath .githooks` 1회 실행 (hook 미등록 상태)
  - T-048(DB 계정 env화) 또는 로컬 postgres 비밀번호 확인 → migration 검사 통과시키기
  - T-047, T-039로 테스트 기반 마련 후 CI 활성화(`.github/workflows/ci.yml.disabled`)
  - 다음 우선 작업: P0 T-001 ~ T-004 (권한 버그, 재현 테스트 먼저)
- 다음 세션이 알아야 할 것:
  - Claude Code 등 `AGENTS.md`를 자동으로 읽지 않는 도구는 세션 시작 시 "AGENTS.md를 읽고 따르라"고 지시할 것
  - Windows 한국어 환경에서 DB 연결 실패는 `UnicodeDecodeError`로 보인다 (verification.md §5)
