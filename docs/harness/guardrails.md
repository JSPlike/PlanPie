# Guardrails — 금지 / 승인 필요 / 보안 체크

`AGENTS.md` §2 절대 규칙의 상세판. 🔒 표시는 `scripts/guard.sh`(pre-commit)가 자동 차단하는 항목이다.

## 1. 금지 (어떤 경우에도 하지 않는다)
| 행동 | 이유 |
|---|---|
| 🔒 `main`/`master`에 직접 커밋·push | 리뷰 없이 배포 브랜치가 바뀜. 개인 브랜치 → PR |
| `git push --force` (공유 브랜치) | 다른 사람의 커밋 유실 |
| 🔒 이미 커밋된 migration 수정·삭제·이름 변경 | 다른 환경의 DB와 이력이 어긋남. 새 migration으로 해결 |
| 🔒 `.env`, 키, 비밀번호, 토큰 커밋 | 유출 시 되돌릴 수 없음. 설정은 환경 변수로 |
| `git commit --no-verify`로 hook 우회 | guard 무력화. 사람이 직접 판단할 일 |
| DB 삭제·초기화(`flush`, `DROP`, volume 삭제) | 데이터 손실 |
| 테스트를 통과시키려고 테스트를 삭제·약화 | 검증 무력화. 테스트가 틀렸다면 이유를 적고 사람에게 확인 |
| 작업 범위 밖 대규모 리팩터링·포맷 변경 | 리뷰 불가능한 diff. backlog에 별도 작업으로 |

## 2. 사람 승인 필요 (진행 전 멈추고 묻는다)
- 의존성 추가·업그레이드 (`requirements.txt`, `package.json`)
- 모델 스키마 변경 (새 migration 생성)
- 배포·인프라 설정 변경 (`deploy/`, `nginx/`, `Jenkinsfile`, Dockerfile, `config/settings*.py`의 보안 관련 값)
- 공개 API 계약 변경 (경로·응답 형식 변경, 엔드포인트 삭제)
- 외부 서비스로 데이터를 보내는 작업 (메일 발송, 외부 API 호출 추가)
- 파일 삭제·대량 이동

## 3. 보안 필수 체크 (백엔드 변경 시)
- [ ] **queryset이 멤버십으로 필터링되는가** — 다른 사람의 캘린더·일정·체크리스트를 조회/수정할 수 없어야 한다.
- [ ] **쓰기 작업에 권한 검사가 있는가** — 수정·삭제는 `docs/architecture/domain-model.md` 권한 매트릭스와 일치해야 한다. serializer 플래그(`can_delete` 등)만 있고 뷰에서 검사하지 않는 경우가 기존 버그의 주 원인이다.
- [ ] **요청 본문의 ID를 신뢰하지 않는가** — `calendar`, `tag_id`, `user_id` 등은 요청자가 접근 가능한 대상인지 확인.
- [ ] **공개(`AllowAny`) API가 개인정보를 노출하지 않는가** — 이메일, 토큰, 멤버 목록 등.
- [ ] **사용자가 바꾸면 안 되는 필드가 read-only인가** — `is_verified`, `email`, `owner`, `created_by` 등.
- [ ] 시크릿·키를 코드에 기본값으로 넣지 않았는가.
- [ ] 비밀번호·토큰을 `print`/로그로 출력하지 않는가.

## 4. 프론트엔드 체크
- [ ] 토큰·개인정보를 `console.log`로 출력하지 않는다.
- [ ] 권한 판단을 화면에서만 하지 않는다 (백엔드에서도 검사되는지 확인).
- [ ] API base URL 결정 로직(`src/services/api.ts`)을 깨지 않는다.

## 5. hook 등록
pre-commit은 저장소 clone 후 1회 등록해야 동작한다.
```bash
git config core.hooksPath .githooks
```
