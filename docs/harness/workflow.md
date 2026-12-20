# Workflow — 작업 루프와 Done 정의

모든 에이전트(모델 무관)와 사람이 같은 순서로 작업한다. 한 세션 = 작업 1개가 기본 단위다.

## 1. 작업 루프

| 단계 | 할 일 | 산출물 |
|---|---|---|
| ① 상황 파악 | `docs/progress.md` 최신 항목과 `docs/tasks/backlog.md`를 읽는다. `git status`로 미커밋 변경을 확인한다. | — |
| ② 작업 선택 | 사람이 지정한 작업, 없으면 backlog에서 **상태 `todo` 중 우선순위가 가장 높은(P0→P3) 것** 1개. 의존 작업이 끝나지 않았으면 건너뛴다. backlog 상태를 `doing`으로 바꾼다. | backlog 갱신 |
| ③ 명세 | 변경 파일이 3개 이상이거나 모델·API 계약이 바뀌면 `docs/tasks/_template.md`를 복사해 `docs/tasks/T-0xx-<요약>.md` 작성. 작은 작업은 생략 가능. | 작업 명세 |
| ④ 테스트 먼저 | 버그는 재현 테스트, 기능은 기대 동작 테스트를 먼저 작성하고 **실패하는 것을 확인**한다. | 실패하는 테스트 |
| ⑤ 구현 | 범위 안에서만 수정한다. 범위 밖 문제를 발견하면 고치지 말고 backlog에 새 항목으로 추가한다. | 코드 |
| ⑥ 검증 | `bash scripts/verify.sh` 실행. UI 변경은 `docs/harness/verification.md` §4의 수동 확인도 수행. | 검증 결과 |
| ⑦ 기록 | backlog 상태 `done`, `docs/progress.md`에 항목 추가, 관련 문서(API 계약·권한 매트릭스 등) 갱신, 커밋. | 커밋 |

## 2. 작업 크기 기준
- 한 작업은 **변경 파일 약 5개 이하, 한 세션 안에 검증까지 끝나는 크기**.
- 더 크면 backlog에서 하위 작업(`T-015a`, `T-015b`…)으로 쪼갠 뒤 첫 번째만 진행한다.

## 3. Done 정의 (모두 충족해야 완료)
- [ ] `bash scripts/verify.sh` 전체 통과 (기존 실패가 있으면 "새로 생긴 실패가 없음"을 명시)
- [ ] 버그 수정·권한 변경에는 이를 검증하는 테스트가 포함됨
- [ ] API·권한·모델이 바뀌었으면 `docs/architecture/api-contract.md` / `domain-model.md` 갱신
- [ ] backlog 상태 갱신, `docs/progress.md` 항목 추가
- [ ] `docs/harness/guardrails.md`의 금지 행동을 하지 않음
- [ ] 커밋 메시지가 `docs/conventions/git.md` 형식을 따름

## 4. 멈춤 규칙 — 다음 경우 작업을 중단하고 사람에게 묻는다
- 같은 검증 실패가 **3회 연속** 해결되지 않을 때
- 작업 범위가 명세보다 커질 때 (변경 파일이 예상의 2배 이상)
- `guardrails.md`의 "승인 필요" 행동이 필요할 때 (의존성 추가, 스키마 변경, 배포 설정 등)
- 요구사항이 모호하거나 문서와 코드가 서로 모순될 때
- 중단할 때는 `docs/progress.md`에 "막힌 지점, 시도한 것, 필요한 결정"을 남기고 backlog 상태를 `blocked`로 바꾼다.

## 5. 세션 종료 시 보고 형식
```
작업: T-0xx <요약>
결과: done | blocked
변경: <파일 목록>
검증: verify.sh 통과/실패 항목
남은 일 / 주의점: ...
```
