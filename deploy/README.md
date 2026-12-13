# EC2 dev 서버 배포

EC2 한 대에서 Docker Compose로 아래 서비스를 실행합니다.

| 서비스 | 내용 | 외부 포트 |
|---|---|---|
| nginx | React 빌드 서빙 + `/api`, `/admin` → Django 프록시 | 80 |
| backend | Django + Gunicorn | 없음 |
| db | PostgreSQL 16 | 없음 |
| redis | Redis 7 (캐시) | 없음 |
| jenkins | 빌드/배포 (별도 compose) | 8080 (내 IP만) |

## URL 구조

| 경로 | 처리 |
|---|---|
| `/` , `/calendars/...` 등 | React (새로고침 시 index.html) |
| `/static/...` | React 빌드 파일 (JS, CSS) |
| `/api/...`, `/admin/...` | Django |
| `/django-static/...` | Django static (관리자 페이지 CSS 등) |
| `/media/...` | 업로드 파일 |

## 1. Jenkins 실행 (EC2에서 최초 1회)

```bash
git clone https://github.com/JSPlike/PlanPie.git ~/planpie
cd ~/planpie/deploy/jenkins
DOCKER_GID=$(getent group docker | cut -d: -f3) docker compose up -d --build
```

초기 관리자 비밀번호:

```bash
docker compose exec jenkins cat /var/jenkins_home/secrets/initialAdminPassword
```

브라우저에서 `http://<EC2 IP>:8080` 접속 → 추천 플러그인 설치 → 관리자 계정 생성

## 2. Jenkins 설정

1. `deploy/.env.example`을 복사해서 실제 값을 채운 `.env` 파일을 내 PC에 만듭니다.
2. **Jenkins 관리 → Credentials → System → Global → Add Credentials**
   - Kind: **Secret file**
   - File: 위에서 만든 `.env`
   - ID: `planpie-env`
3. **새로운 Item → Pipeline**
   - Definition: Pipeline script from SCM
   - SCM: Git, Repository URL: `https://github.com/JSPlike/PlanPie.git`
   - Branch: `*/main` (배포할 브랜치)
   - Script Path: `Jenkinsfile`
4. **Build Now**

## 3. 확인

```bash
cd ~/planpie/deploy && docker compose ps
```

- `http://<EC2 IP>` → React 화면
- `http://<EC2 IP>/admin/` → Django 관리자

관리자 계정 생성:

```bash
docker compose -p planpie-dev exec backend python manage.py createsuperuser
```

로그 보기:

```bash
docker compose -p planpie-dev logs -f backend
```

## 참고

- 이메일 계정(`EMAIL_HOST_USER`)을 비워두면 인증 메일은 발송되지 않고 backend 로그에 출력됩니다.
- DB 데이터는 Docker 볼륨 `planpie-dev_pgdata`에 저장됩니다. 배포를 반복해도 유지됩니다.
- 로컬 개발 방식(`run_dev.sh`, `settings_local.py`)은 그대로 동작합니다. `settings.py`는 환경변수가 없으면 기존 값을 그대로 씁니다.
