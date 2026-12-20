# 선택 사항: make가 설치된 환경용 단축 명령. 실제 로직은 scripts/*.sh에 있다.
# make가 없으면(Windows Git Bash 기본) 오른쪽 명령을 직접 실행한다.

.PHONY: verify verify-backend verify-web smoke guard hooks

verify:          ## 전체 검증
	bash scripts/verify.sh

verify-backend:  ## backend만 검증
	bash scripts/verify.sh backend

verify-web:      ## web만 검증
	bash scripts/verify.sh web

smoke:           ## 실행 중인 서버에 API 스모크 테스트
	bash scripts/smoke_api.sh

guard:           ## 스테이징된 변경의 보호 규칙 검사
	bash scripts/guard.sh

hooks:           ## git hook 등록 (clone 후 1회)
	git config core.hooksPath .githooks
