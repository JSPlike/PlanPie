# 공휴일 API 연동 가이드

공공데이터포털 API를 사용하여 공휴일 데이터를 자동으로 가져오는 방법입니다.

## 1. 공공데이터포털 API 키 발급

1. [공공데이터포털](https://www.data.go.kr/)에 접속하여 회원가입/로그인
2. 검색창에 "국경일 정보" 또는 "행정안전부_국경일 정보" 검색
3. "행정안전부_국경일 정보" API 선택
4. "활용신청" 버튼 클릭하여 신청서 제출
5. 승인 후 "마이페이지 > 개발계정 > 인증키"에서 API 키 확인

## 2. 환경 변수 설정

### 로컬 개발 환경

`.env` 파일 또는 환경 변수에 추가:

```bash
DATA_GO_KR_API_KEY=your_api_key_here
```

또는 `backend/config/settings_local.py`에 직접 추가:

```python
DATA_GO_KR_API_KEY = 'your_api_key_here'
```

### Docker 환경

`docker-compose.dev.yml`의 `environment` 섹션에 추가:

```yaml
environment:
  - DATA_GO_KR_API_KEY=your_api_key_here
```

## 3. 공휴일 데이터 동기화

### 기본 사용법 (현재 연도 + 다음 연도)

```bash
cd backend
source venv/bin/activate
python manage.py sync_holidays
```

### 특정 연도 지정

```bash
# 단일 연도
python manage.py sync_holidays --year 2025

# 여러 연도
python manage.py sync_holidays --year 2024 --year 2025 --year 2026

# 또는 쉼표로 구분
python manage.py sync_holidays --years 2024,2025,2026
```

### API 키 직접 지정

```bash
python manage.py sync_holidays --api-key your_api_key_here
```

### 기존 데이터 덮어쓰기

```bash
python manage.py sync_holidays --force
```

## 4. 주기적 업데이트 (선택사항)

### Cron Job 설정 (Linux/macOS)

매월 1일에 자동으로 다음 연도 공휴일을 업데이트:

```bash
# crontab 편집
crontab -e

# 다음 줄 추가 (매월 1일 오전 2시 실행)
0 2 1 * * cd /path/to/PlanPie/backend && source venv/bin/activate && python manage.py sync_holidays --year $(date +%Y) --year $(date -d "+1 year" +%Y)
```

### Django Management Command 스케줄러

Celery 등을 사용하여 주기적으로 실행할 수 있습니다.

## 5. 확인

Django Admin에서 공휴일 데이터 확인:

```
http://localhost:8000/admin/calendars/holiday/
```

또는 API로 확인:

```bash
curl http://localhost:8000/api/holidays/?year=2025
```

## 6. 문제 해결

### API 키 오류

```
API 키가 설정되지 않았습니다.
```

**해결 방법:**
- 환경 변수 `DATA_GO_KR_API_KEY` 확인
- 또는 `--api-key` 옵션 사용

### API 응답 오류

```
API 오류: SERVICE_KEY_IS_NOT_REGISTERED_ERROR
```

**해결 방법:**
- 공공데이터포털에서 API 키가 승인되었는지 확인
- API 키가 올바른지 확인

### 데이터가 없음

```
2025년 공휴일 데이터가 없습니다.
```

**해결 방법:**
- 해당 연도의 공휴일이 아직 등록되지 않았을 수 있음
- 다른 연도로 시도해보세요

## 참고

- API 문서: https://www.data.go.kr/tcs/dss/selectApiDataDetailView.do?publicDataPk=15012690
- 공공데이터포털: https://www.data.go.kr/


