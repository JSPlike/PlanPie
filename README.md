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