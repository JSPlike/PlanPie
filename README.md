# PlanPie
PlanPie 캘린더 애플리케이션 (Django + React + React Native)

## 🚀 개발 환경 실행 방법

### 방법 1: 로컬 개발 환경 (권장)
```bash
# 로컬 PostgreSQL 필요
brew install postgresql
brew services start postgresql

# 데이터베이스 생성
createdb plan_pie_db

# 로컬 개발 환경 실행
./run_local.sh
```

### 방법 2: Docker 개발 환경
```bash
# Docker 개발 환경 실행
./run_docker.sh
```

### 방법 3: Windows 로컬 개발 환경
`run_local.sh` / `run_dev.sh` / `stop_dev.sh`는 macOS·Linux 전용 명령(`lsof`, `pkill`, `venv/bin/activate`)을 사용하므로 Windows에서는 아래처럼 백엔드와 프론트엔드를 각각 실행합니다. (예시는 PowerShell 기준)

#### 1) PostgreSQL 설치 및 DB 생성
1. [PostgreSQL 공식 설치 프로그램](https://www.postgresql.org/download/windows/)으로 설치 (설치 시 `postgres` 계정 비밀번호를 지정)
2. `settings_local.py`는 `postgres` / `postgres` 계정을 사용하므로 비밀번호를 맞추고 DB를 생성합니다. (경로의 `17`은 설치 버전에 맞게 변경)
```powershell
$psql = "C:\Program Files\PostgreSQL\17\bin\psql.exe"
& $psql -U postgres -h 127.0.0.1 -c "ALTER USER postgres PASSWORD 'postgres';"   # 설치 시 지정한 비밀번호 입력
& $psql -U postgres -h 127.0.0.1 -c "CREATE DATABASE plan_pie_db;"
```

#### 2) 백엔드 설정 및 실행
```powershell
cd backend
python -m venv venv
.\venv\Scripts\python.exe -m pip install -r requirements.txt

$env:PYTHONUTF8 = "1"                                  # 한글/이모지 출력 시 UnicodeEncodeError(cp949) 방지
$env:DJANGO_SETTINGS_MODULE = "config.settings_local"  # Redis 없이 실행 (기본 settings는 Redis 필요)

.\venv\Scripts\python.exe manage.py migrate
.\venv\Scripts\python.exe manage.py runserver          # 다른 기기에서 접속하려면: runserver 0.0.0.0:8000
```
> 💡 `$env:` 변수는 현재 PowerShell 창에서만 유지되므로, 새 창을 열면 다시 설정해야 합니다.
> Git Bash에서는 `PYTHONUTF8=1 DJANGO_SETTINGS_MODULE=config.settings_local ./venv/Scripts/python.exe manage.py runserver` 형태로 실행합니다.

#### 3) 프론트엔드 설정 및 실행 (새 터미널)
```powershell
cd web
npm install
npm start
```
같은 와이파이의 휴대폰에서 접속하려면 (`npm run start:network`는 bash 문법이라 PowerShell에서 동작하지 않음):
```powershell
$env:HOST = "0.0.0.0"; $env:PORT = "3000"; $env:DANGEROUSLY_DISABLE_HOST_CHECK = "true"; npm start
```
이때 백엔드도 `runserver 0.0.0.0:8000`으로 실행해야 하며, 휴대폰에서 `http://<PC의 IP>:3000`으로 접속합니다. (PC IP는 `ipconfig`로 확인, 필요 시 Windows 방화벽에서 3000/8000 포트 허용)

#### Windows 트러블슈팅
- **`UnicodeDecodeError: 'utf-8' codec can't decode byte ...` (DB 연결 시)**
  한국어 Windows의 PostgreSQL이 cp949로 에러 메시지를 보내 psycopg2가 원래 에러를 표시하지 못하는 경우입니다. 대부분 **비밀번호 인증 실패** 또는 **DB 미존재**이므로 1) 단계의 계정 비밀번호와 `plan_pie_db` 생성 여부를 확인하세요.
- **`UnicodeEncodeError: 'cp949' codec can't encode character ...`**
  `PYTHONUTF8=1` 환경 변수를 설정하지 않은 경우입니다.
- **`ModuleNotFoundError: No module named 'django'`**
  venv에 패키지가 설치되지 않은 경우입니다. `.\venv\Scripts\python.exe -m pip install -r requirements.txt`를 실행하세요.

## 📁 프로젝트 구조
```
PlanPie/
├── backend/          # Django 백엔드
├── web/             # React 웹 프론트엔드
├── mobile/          # React Native 모바일 앱
├── run_local.sh     # 로컬 개발 실행 스크립트
├── run_docker.sh    # Docker 개발 실행 스크립트
└── docker-compose.dev.yml  # Docker 개발 설정
```

## 🔧 환경별 설정

### 로컬 개발 환경
- **백엔드**: `http://localhost:8000`
- **프론트엔드**: `http://localhost:3000`
- **데이터베이스**: 로컬 PostgreSQL
- **설정 파일**: `backend/config/settings_local.py`

### Docker 개발 환경
- **백엔드**: `http://localhost:8000`
- **프론트엔드**: `http://localhost:3000`
- **데이터베이스**: Docker PostgreSQL
- **설정 파일**: `backend/config/settings_docker.py`

## 🗄️ 데이터베이스 마이그레이션

### 로컬 환경
```bash
cd backend
source venv/bin/activate
export DJANGO_SETTINGS_MODULE=config.settings_local
python manage.py makemigrations
python manage.py migrate
```

### 로컬 환경 (Windows PowerShell)
```powershell
cd backend
$env:PYTHONUTF8 = "1"
$env:DJANGO_SETTINGS_MODULE = "config.settings_local"
.\venv\Scripts\python.exe manage.py makemigrations
.\venv\Scripts\python.exe manage.py migrate
```

### Docker 환경
```bash
docker-compose -f docker-compose.dev.yml exec backend python manage.py makemigrations
docker-compose -f docker-compose.dev.yml exec backend python manage.py migrate
```

## 🛑 서버 종료

### 로컬 환경
- `Ctrl+C` 또는 터미널에서 프로세스 종료

### Docker 환경
```bash
docker-compose -f docker-compose.dev.yml down
```



프로필 상세 페이지와 및 수정모달구현
구현된 기능
백엔드
User 모델에 필드 추가
status_message: 상태 메시지 (최대 100자)
birth_date_public: 생년월일 공개 여부
Serializer 업데이트
UserSerializer와 UpdateProfileSerializer에 새 필드 추가
마이그레이션 생성 완료
프론트엔드
프로필 페이지 개선
확대된 프로필 사진 (200x200px)
상태 메시지 표시
깔끔한 레이아웃
프로필 수정 모달
모달 형태로 간단한 수정
수정 가능한 항목:
프로필 사진 (이미지 업로드/제거)
이름, 성
상태 메시지 (최대 100자)
생년월일
생년월일 공개 여부 (체크박스)
실시간 이미지 미리보기
문자 수 카운터
주요 특징
모달 디자인: 깔끔한 모달 UI
이미지 업로드: 드래그 앤 드롭 대신 버튼 클릭
실시간 미리보기: 이미지 선택 시 즉시 미리보기
반응형 디자인: 모바일 최적화
마이그레이션 파일이 생성되었습니다. 다음 명령으로 적용하세요: