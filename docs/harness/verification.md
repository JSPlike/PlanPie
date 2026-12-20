# Verification — 검증 방법과 통과 기준

"완료"의 판정 기준은 에이전트의 주장이 아니라 `scripts/verify.sh`의 종료 코드다.

## 1. 실행
```bash
bash scripts/verify.sh            # 전체 (backend + web)
bash scripts/verify.sh backend    # backend만
bash scripts/verify.sh web        # web만
VERIFY_BUILD=1 bash scripts/verify.sh   # 프로덕션 빌드까지
```
- 종료 코드 `0` = 통과, `1` = 실패. 마지막에 단계별 PASS/FAIL 요약이 출력된다.
- 기본 settings는 `config.settings_local` (Redis 불필요). 바꾸려면 `DJANGO_SETTINGS_MODULE`을 지정.

## 2. 단계와 의미
| 단계 | 명령 | 막는 것 |
|---|---|---|
| django check | `manage.py check` | 설정 오류, 잘못된 모델/URL 선언 |
| migration 누락 검사 | `manage.py makemigrations --check --dry-run` | 모델을 바꾸고 migration을 안 만든 경우 |
| backend tests | `manage.py test --noinput` | 기능·권한 회귀 |
| web typecheck | `npx tsc --noEmit` | 타입 오류, 존재하지 않는 API 함수 호출 |
| web tests | `CI=true react-scripts test --watchAll=false --passWithNoTests --transformIgnorePatterns "node_modules/(?!axios)/"` | 컴포넌트 회귀 |
| web build (선택) | `npm run build` | 빌드 실패, 경고를 에러로 보는 CI 환경 문제 |

## 3. 사전 조건
- **PostgreSQL**이 127.0.0.1:5432에서 실행 중이어야 한다 (postgres/postgres). 테스트는 `test_plan_pie_db`를 자동 생성·삭제하므로 DB 생성 권한이 필요하다.
- backend venv: `backend/venv` (Windows는 `venv/Scripts/python.exe`, macOS/Linux는 `venv/bin/python`을 자동 탐지).
- web: `cd web && npm install` 완료.

## 4. UI 변경 시 수동 확인
자동 테스트가 부족하므로 화면을 바꾼 작업은 아래를 확인하고 결과를 progress에 적는다.
1. `./run_local.sh`(또는 backend `runserver` + web `npm start`) 실행
2. 변경한 화면을 실제로 열어 정상 경로와 오류 경로를 각각 1회 수행
3. 브라우저 콘솔에 새 에러가 없는지 확인
4. API 동작을 바꿨다면 `bash scripts/smoke_api.sh`로 주요 시나리오 확인 (로컬 DB 전용 — 테스트 데이터가 생성됨)

## 5. 실패 해석
| 증상 | 원인 / 조치 |
|---|---|
| `could not connect to server` / `connection refused` | PostgreSQL 미실행. 서비스를 시작한다. |
| DB 연결 중 `UnicodeDecodeError: 'utf-8' codec can't decode byte ...` | **Windows 한국어 환경의 DB 연결 실패**(대개 비밀번호 불일치). PostgreSQL이 한글(cp949) 오류 메시지를 보내 psycopg2가 해석하지 못하는 것. `settings_local`의 postgres/postgres 계정으로 `psql -U postgres -h 127.0.0.1` 접속이 되는지 확인. |
| `SyntaxError: Cannot use import statement outside a module` (axios) | jest가 ESM 패키지를 변환하지 못함. verify.sh는 `--transformIgnorePatterns "node_modules/(?!axios)/"`로 처리한다. 직접 실행할 때도 같은 옵션을 붙인다. |
| `permission denied to create database` | DB 사용자에 CREATEDB 권한 부여 필요. |
| `No changes detected` 아닌 migration 출력 + 실패 | 모델 변경에 대한 migration 누락. `makemigrations` 후 새 파일을 커밋. (기존 migration 수정 금지) |
| `UnicodeEncodeError` | 콘솔 인코딩 문제. verify.sh는 `PYTHONIOENCODING=utf-8`을 설정하므로 직접 실행할 때도 동일하게 설정. |
| tsc 오류가 내가 건드리지 않은 파일에서 발생 | 기존 오류일 수 있다. `git stash` 후 재실행해 기존 실패인지 확인하고, 기존 실패면 progress에 명시하고 backlog에 추가. |
| `Ran 0 tests` / 요약의 `WARN` | 테스트가 없다는 뜻이지 통과가 아니다. 작업과 관련된 테스트를 추가한다. |

## 6. 기존 실패 다루기
- 작업 시작 전에 verify를 한 번 실행해 **기준선(baseline)** 을 기록한다.
- 완료 조건은 "전체 통과" 또는 "기준선 대비 새로운 실패 없음 + 작업 관련 테스트 통과"다. 후자라면 보고서에 기존 실패 항목을 명시한다.
- 현재 기준선은 `docs/progress.md` 최신 항목을 본다.
