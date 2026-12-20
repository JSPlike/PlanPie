# Backend Conventions (Django / DRF)

새 코드와 수정하는 코드에 적용한다. 기존 코드를 이 규칙에 맞추는 대규모 변경은 별도 backlog 작업으로 한다.

## 1. 권한
- 모든 queryset은 요청자가 접근할 수 있는 범위로 필터링한다 (`get_queryset`에서 멤버십 조건).
- 쓰기 작업(생성·수정·삭제)은 **뷰에서** 권한을 검사한다. serializer의 `can_*` 플래그는 표시용이며 검사를 대신하지 않는다.
- 권한 규칙은 `docs/architecture/domain-model.md` §3을 따른다. `calendars/permissions.py`의 permission 클래스가 생기면(T-026) 그것을 쓴다.
- 공개 API는 `permission_classes = [AllowAny]`를 명시하고, 응답에 개인정보를 담지 않는 전용 serializer를 쓴다.
- 요청 본문으로 받은 외래키(`calendar`, `tag_id`, `user_id`)는 요청자가 접근 가능한 대상인지 확인한다.

## 2. 뷰와 URL
- ViewSet의 추가 동작은 `@action`으로 정의한다. `calendars/urls.py`에 수동 경로를 추가하면 그 action이 실제로 존재하는지 확인하고 테스트로 호출한다.
- 뷰는 얇게: 요청 검증 → 서비스 호출 → 응답. 여러 모델을 바꾸거나 메일을 보내는 로직은 `services.py`로 뺀다.
- 여러 행을 바꾸는 작업은 `transaction.atomic`으로 감싼다. unique 제약이 있는 생성은 `get_or_create` 또는 IntegrityError 처리로 500을 막는다.

## 3. Serializer
- 사용자가 바꾸면 안 되는 필드는 `read_only_fields`에 둔다 (`owner`, `created_by`, `is_verified`, `email` 등).
- 입력 검증은 serializer에서 (`validate_<field>`, `validate`). 뷰에서 `request.data.get()`으로 직접 꺼내 쓰지 않는다.
- 조건식은 괄호로 의도를 명확히 한다 (T-001 버그의 원인).

## 4. 응답과 에러
- 성공: 생성 201, 삭제 204(본문 없음), 그 외 200.
- 에러: `{"error": "<한국어 메시지>"}` + 적절한 상태 코드(400 / 403 / 404). 존재를 숨겨야 하는 리소스는 403 대신 404.
- 통일된 에러 형식(T-030)이 도입되면 이 절을 갱신한다.

## 5. 쿼리
- 목록 serializer에서 관계를 읽으면 `select_related` / `prefetch_related`, 개수는 `annotate(Count(...))`.
- 반복문 안에서 쿼리를 실행하지 않는다.
- 일정처럼 계속 늘어나는 데이터는 기간이나 페이지로 제한해서 조회한다.

## 6. 설정·보안
- 시크릿·키는 환경 변수(`decouple.config`)로만 읽는다. 코드 기본값에 실제 키를 넣지 않는다.
- `print` 대신 `logging`. 비밀번호·토큰은 로그에 남기지 않는다.

## 7. 테스트
- 위치: 앱별 `tests.py` (커지면 `tests/` 패키지로 `test_<대상>.py`).
- API 테스트는 `rest_framework.test.APITestCase` + `force_authenticate`.
- 이름: `test_<행동>_<조건>_<기대결과>` 예) `test_delete_event_by_non_author_member_returns_403`.
- 권한 관련 변경은 허용 경우 1개 이상 + 거부 경우 1개 이상을 테스트한다.

## 8. 기타
- 모델을 바꾸면 같은 커밋에 migration을 포함한다. 기존 migration은 수정하지 않는다.
- 주석과 사용자 메시지는 한국어.
