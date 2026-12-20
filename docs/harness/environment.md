# Environment — 실행 환경

## 1. 처음 실행하기 (로컬)
```bash
# 0) 필요: Python 3.11+, Node 18+ (현재 개발 PC는 Node 22), PostgreSQL, (선택) Redis
# 1) DB 준비
psql -U postgres -c "CREATE DATABASE plan_pie_db;"

# 2) backend
cd backend
python -m venv venv
source venv/Scripts/activate      # macOS/Linux: source venv/bin/activate
pip install -r requirements.txt
export DJANGO_SETTINGS_MODULE=config.settings_local
python manage.py migrate
python manage.py createsuperuser  # 관리자 계정 (선택)
python manage.py runserver

# 3) web (새 터미널)
cd web && npm install && npm start

# 4) hook 등록 (1회)
git config core.hooksPath .githooks
```
한 번에 실행: `./run_local.sh` (backend settings_local + web, 포그라운드).

## 2. Settings 모듈
| 모듈 | 용도 | DB | 캐시 |
|---|---|---|---|
| `config.settings` | 기본값, `run_dev.sh` | env 변수(`DB_*`), 기본 127.0.0.1 | **Redis 필요** |
| `config.settings_local` | 로컬 개발, verify.sh 기본값 | postgres/postgres@127.0.0.1 하드코딩 | 인메모리 |
| `config.settings_docker` | docker compose | 호스트 `db` | 호스트 `redis` |

## 3. 환경 변수
`config.settings`가 읽는 값. 운영(EC2)은 `deploy/.env.example`을 복사해 사용한다.

| 이름 | 용도 | 기본값(개발) | 운영 필수 |
|---|---|---|---|
| `DJANGO_SECRET_KEY` | 서명 키 | insecure 기본값 | ✅ |
| `DJANGO_DEBUG` | 디버그 모드 | `True` | ✅ (`False`) |
| `DJANGO_ALLOWED_HOSTS` | 허용 호스트(콤마 구분) | `*` | ✅ |
| `DJANGO_CSRF_TRUSTED_ORIGINS` | CSRF 신뢰 origin | 빈 값 | ✅ |
| `CORS_ALLOW_ALL_ORIGINS` | CORS 전체 허용 | `True` | ✅ (`False`) |
| `DB_NAME` / `DB_USER` / `DB_PASSWORD` / `DB_HOST` / `DB_PORT` | PostgreSQL | plan_pie_db / postgres / postgres / 127.0.0.1 / 5432 | ✅ |
| `REDIS_URL` | 캐시 | `redis://127.0.0.1:6379/1` | ✅ |
| `FRONTEND_URL` | 공유·인증 링크 생성 | `http://localhost:3000` | ✅ |
| `EMAIL_HOST_USER` / `EMAIL_HOST_PASSWORD` | SMTP. 비우면 콘솔 출력 | 빈 값 | 메일 사용 시 |
| `GOOGLE_CLIENT_ID` / `KAKAO_REST_API_KEY` | 소셜 로그인 검증 | 하드코딩 기본값 | ✅ |
| `DATA_GO_KR_API_KEY` | 공휴일 동기화(`sync_holidays`) | 없음 | 공휴일 사용 시 |
| `REACT_APP_API_URL` | web API 주소 | 자동 결정(아래) | 빌드 시 |
| `REACT_APP_GOOGLE_CLIENT_ID` / `REACT_APP_KAKAO_APP_KEY` | web 소셜 로그인 (공개 값) | — | 빌드 시 |

web API 주소 자동 결정: `REACT_APP_API_URL` → (development + LAN IP 접속) `http://<호스트>:8000/api` → `http://localhost:8000/api`.

## 4. Windows / Git Bash 주의
- `run_dev.sh`·`stop_dev.sh`는 `lsof`, `pkill`을 쓰므로 Windows에서 동작하지 않을 수 있다. backend/web을 각각 직접 실행한다.
- venv 경로는 `venv/Scripts/` (macOS/Linux는 `venv/bin/`).
- `make`가 기본 설치되어 있지 않다 → `bash scripts/*.sh`를 직접 실행.
- Python 출력 인코딩 오류 시 `export PYTHONIOENCODING=utf-8`.
- Git Bash는 `/tmp/...` 경로를 Windows 프로그램 인자에서만 변환한다. 스크립트 안에서는 상대 경로를 쓴다.

## 5. 데이터
- 공휴일: `python manage.py sync_holidays` (`DATA_GO_KR_API_KEY` 필요, `docs/setup/HOLIDAY_API_SETUP.md` 참고).
- 테스트 사용자·캘린더: `bash scripts/smoke_api.sh`가 매 실행마다 생성한다 (로컬 DB 전용).
- 업로드 파일: `backend/media/` (git에 올리지 않는다).
