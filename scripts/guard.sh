#!/usr/bin/env bash
# 보호 대상 변경 검사 — 에이전트가 규칙을 무시해도 커밋 단계에서 차단한다.
# .githooks/pre-commit 에서 호출되며, 직접 실행도 가능: bash scripts/guard.sh
#
# 검사 항목 (스테이징된 변경 기준):
#   1. main/master 브랜치 직접 커밋
#   2. 이미 존재하는 migration 파일 수정·삭제·이름 변경 (새 migration 추가는 허용)
#   3. .env 계열 파일 커밋 (.env.example 은 허용)
#   4. 추가된 줄의 대표적인 시크릿 패턴 (개인키, AWS 키 등)
#
# 차단 해제가 정말 필요하면 사람이 직접 판단한다 (에이전트는 --no-verify 사용 금지).

set -u
FAIL=0
err() { echo "❌ [guard] $*" >&2; FAIL=1; }

# 1. 보호 브랜치
branch="$(git symbolic-ref --short HEAD 2>/dev/null || echo "")"
case "$branch" in
  main|master) err "'$branch' 브랜치에 직접 커밋할 수 없습니다. 개인 브랜치(dev_<이름>)에서 작업 후 PR로 merge하세요." ;;
esac

# 2. 기존 migration 변경
changed_migrations="$(git diff --cached --name-only --diff-filter=MDR -- '*/migrations/*.py' | grep -v '__init__\.py$' || true)"
if [ -n "$changed_migrations" ]; then
  err "이미 커밋된 migration 파일은 수정·삭제할 수 없습니다. 새 migration을 만드세요:"
  echo "$changed_migrations" | sed 's/^/      /' >&2
fi

# 3. .env 파일
env_files="$(git diff --cached --name-only --diff-filter=ACMR | grep -E '(^|/)\.env(\.[^/]*)?$' | grep -vE '\.env\.example$' || true)"
if [ -n "$env_files" ]; then
  err ".env 파일은 커밋할 수 없습니다 (시크릿 포함 가능):"
  echo "$env_files" | sed 's/^/      /' >&2
fi

# 4. 시크릿 패턴 (추가된 줄만)
secret_hits="$(git diff --cached -U0 --diff-filter=ACMR \
  | grep -E '^\+' | grep -vE '^\+\+\+' \
  | grep -nE -- '-----BEGIN [A-Z ]*PRIVATE KEY-----|AKIA[0-9A-Z]{16}|xox[baprs]-[0-9A-Za-z-]{10,}|ghp_[0-9A-Za-z]{36}' || true)"
if [ -n "$secret_hits" ]; then
  err "시크릿으로 보이는 값이 추가되었습니다. 환경 변수로 옮기세요."
fi

if [ "$FAIL" -eq 0 ]; then
  echo "✅ [guard] 통과"
fi
exit "$FAIL"
