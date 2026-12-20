# Git Conventions

## 1. 브랜치
| 브랜치 | 용도 |
|---|---|
| `main` | 배포 기준. 직접 커밋·push 금지 (pre-commit이 커밋 차단) |
| `dev_<이름>` | 개인 작업 브랜치 (예: `dev_ssm`, `dev_jyp`) |
| `feat/T-0xx-<요약>` | (선택) 작업 단위 브랜치. 끝나면 개인 브랜치 또는 main으로 PR |

## 2. 커밋 메시지
```
<type>(T-0xx): <한국어 요약, 50자 이내>

<본문: 무엇을, 왜 (선택)>
```
- type: `feat` 기능 · `fix` 버그 · `refactor` 동작 변화 없는 구조 변경 · `test` 테스트 · `docs` 문서 · `chore` 설정·빌드
- backlog와 관련 없는 작업은 `(T-0xx)`를 생략한다.
- 예) `fix(T-001): 일정 생성 시 캘린더 멤버 권한 검사 복구`
- 한 커밋 = 한 가지 목적. 코드와 그에 대한 테스트·문서 갱신은 같은 커밋에 넣는다.
- AI 에이전트가 작성한 커밋은 각 도구의 공동 작성자 표기(Co-Authored-By 등)를 유지해도 된다.

## 3. PR
1. 커밋 전 `bash scripts/verify.sh` 통과 확인
2. `git push origin <브랜치>`
3. PR 생성 (웹 또는 `gh pr create --base main --head <브랜치> --fill`)
4. `.github/pull_request_template.md` 체크리스트 작성
5. 리뷰 승인 후 merge. 에이전트는 merge하지 않는다 (사람이 판단).

## 4. main 최신 내용 반영
```bash
git fetch origin
git switch dev_<이름>
git merge origin/main        # 충돌 해결 후 verify.sh 재실행
```
공유 브랜치에서 rebase나 force push는 하지 않는다.

## 5. 저장소 설정 (clone 후 1회)
```bash
git config core.hooksPath .githooks
```
