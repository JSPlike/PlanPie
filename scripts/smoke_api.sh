#!/usr/bin/env bash
# 주요 API 시나리오 스모크 테스트 — 실행 중인 서버에 실제 요청을 보낸다.
#
# 사용법:
#   (서버 실행 후) bash scripts/smoke_api.sh
#   API_URL=http://192.168.0.10:8000/api bash scripts/smoke_api.sh
#
# ⚠️ 매 실행마다 테스트 사용자 2명·캘린더·일정이 DB에 생성된다. 로컬/개발 DB에서만 실행할 것.
# 시나리오: 회원가입(A, B) → A 로그인 → 캘린더 생성 → 일정 생성/조회 → 공유 링크 → B 참여 → 공휴일 조회

set -u
API="${API_URL:-http://localhost:8000/api}"
STAMP="$(date +%s)"
PASS=0; FAIL=0

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
PY="$ROOT/backend/venv/Scripts/python.exe"
[ -x "$PY" ] || PY="$ROOT/backend/venv/bin/python"
[ -x "$PY" ] || PY="$(command -v python3 || command -v python)"

# JSON에서 값 꺼내기: echo "$json" | jget "['access']"
jget() { "$PY" -c "import sys,json; d=json.load(sys.stdin); print(d$1)" 2>/dev/null; }

# 요청: req METHOD PATH [JSON] [TOKEN] → 본문은 $BODY, 상태코드는 $CODE
req() {
  local method="$1" path="$2" data="${3:-}" token="${4:-}"
  local args=(-s -o /tmp/smoke_body.$$ -w '%{http_code}' -X "$method" "$API$path" -H 'Content-Type: application/json')
  [ -n "$token" ] && args+=(-H "Authorization: Bearer $token")
  [ -n "$data" ] && args+=(--data "$data")
  CODE="$(curl "${args[@]}")"
  BODY="$(cat /tmp/smoke_body.$$ 2>/dev/null)"
}

check() { # check "설명" 기대코드
  if [ "$CODE" = "$2" ]; then echo "  ✅ $1 ($CODE)"; PASS=$((PASS+1))
  else echo "  ❌ $1 — 기대 $2, 실제 $CODE"; echo "     $BODY" | head -c 300; echo; FAIL=$((FAIL+1)); fi
}

register() { # register 접두어 → 토큰 출력
  local email="smoke_${1}_${STAMP}@example.com"
  req POST /accounts/register/ "{\"email\":\"$email\",\"username\":\"smoke_${1}_${STAMP}\",\"password\":\"Smoke!2345pw\",\"password2\":\"Smoke!2345pw\"}"
  check "회원가입 $1" 201
  req POST /accounts/login/ "{\"email\":\"$email\",\"password\":\"Smoke!2345pw\"}"
  check "로그인 $1" 200
}

echo "API: $API"

register a; TOKEN_A="$(echo "$BODY" | jget "['access']")"
register b; TOKEN_B="$(echo "$BODY" | jget "['access']")"

req GET /accounts/user/ "" "$TOKEN_A";                         check "내 정보 조회" 200
req POST /calendars/ '{"name":"스모크 캘린더","calendar_type":"shared"}' "$TOKEN_A"; check "캘린더 생성" 201
CAL_ID="$(echo "$BODY" | jget "['id']")"

req POST /events/ "{\"calendar\":\"$CAL_ID\",\"title\":\"스모크 일정\",\"start_date\":\"2026-01-01T10:00:00+09:00\",\"end_date\":\"2026-01-01T11:00:00+09:00\"}" "$TOKEN_A"
check "일정 생성" 201
req GET /events/ "" "$TOKEN_A";                                check "일정 목록" 200

req GET "/calendars/$CAL_ID/share_link/" "" "$TOKEN_A";        check "공유 링크 조회(관리자)" 200
SHARE="$(echo "$BODY" | jget "['share_token']")"

req GET "/calendars/share/?share_token=$SHARE";                check "공유 토큰 미리보기(비로그인)" 200
req POST /calendars/join/ "{\"share_token\":\"$SHARE\"}" "$TOKEN_B"; check "공유 링크로 참여(B)" 200
req GET "/calendars/$CAL_ID/" "" "$TOKEN_B";                   check "참여 후 캘린더 조회(B)" 200
req GET "/holidays/?year=2026";                                check "공휴일 조회(비로그인)" 200

rm -f /tmp/smoke_body.$$
echo
echo "스모크 결과: 통과 $PASS / 실패 $FAIL"
[ "$FAIL" -eq 0 ]
