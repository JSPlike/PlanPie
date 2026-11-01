"""
공공데이터포털 API를 사용하여 공휴일 데이터를 동기화하는 관리 명령어

사용법:
    python manage.py sync_holidays --year 2025
    python manage.py sync_holidays --year 2024 --year 2025
    python manage.py sync_holidays --years 2024,2025,2026
    python manage.py sync_holidays  # 현재 연도와 다음 연도
"""

from django.core.management.base import BaseCommand
from django.conf import settings
from calendars.models import Holiday
from datetime import datetime
import requests
import xml.etree.ElementTree as ET
from typing import List
from urllib.parse import urlencode, quote


class Command(BaseCommand):
    help = '공공데이터포털 API를 사용하여 공휴일 데이터를 동기화합니다'

    # API 엔드포인트 및 메서드 정의
    BASE_URL = 'http://apis.data.go.kr/B090041/openapi/service/SpcdeInfoService'
    
    # 사용 가능한 메서드들
    METHODS = {
        'getRestDeInfo': '휴일 정보 조회',
        'getHoliDeInfo': '국경일 정보 조회',
        'getAnniversaryInfo': '기념일 정보 조회',
        'get24DivisionsInfo': '24절기 정보 조회',
        'getSundryDayInfo': '잡절 정보 조회',
    }

    def add_arguments(self, parser):
        parser.add_argument(
            '--year',
            type=int,
            action='append',
            dest='years',
            help='동기화할 연도 (여러 번 사용 가능)',
        )
        parser.add_argument(
            '--years',
            type=str,
            help='동기화할 연도 목록 (쉼표로 구분, 예: 2024,2025,2026)',
        )
        parser.add_argument(
            '--api-key',
            type=str,
            help='공공데이터포털 API 키 (환경 변수 DATA_GO_KR_API_KEY가 없을 때 사용)',
        )
        parser.add_argument(
            '--method',
            type=str,
            default='getRestDeInfo',
            choices=list(self.METHODS.keys()),
            help=f'API 메서드 선택 (기본값: getRestDeInfo)',
        )
        parser.add_argument(
            '--force',
            action='store_true',
            help='기존 공휴일 데이터를 덮어씁니다',
        )
        parser.add_argument(
            '--test',
            action='store_true',
            help='API 연결만 테스트하고 데이터를 저장하지 않습니다',
        )
        parser.add_argument(
            '--verbose',
            action='store_true',
            help='상세한 디버깅 정보를 출력합니다',
        )

    def handle(self, *args, **options):
        # API 키 가져오기
        api_key = options.get('api_key') or getattr(settings, 'DATA_GO_KR_API_KEY', None)
        if not api_key:
            self.stdout.write(
                self.style.ERROR(
                    'API 키가 설정되지 않았습니다.\n'
                    '환경 변수 DATA_GO_KR_API_KEY를 설정하거나 --api-key 옵션을 사용하세요.\n'
                    '공공데이터포털(https://www.data.go.kr/)에서 API 키를 발급받으세요.\n'
                    '활용신청: https://www.data.go.kr/data/15012690/openapi.do'
                )
            )
            return

        # 연도 목록 결정
        years = self._get_years(options)
        
        if not years:
            self.stdout.write(
                self.style.ERROR('동기화할 연도를 지정해주세요.')
            )
            return

        method = options.get('method', 'getRestDeInfo')
        
        self.stdout.write(
            self.style.SUCCESS(
                f'공휴일 데이터 동기화 시작: {", ".join(map(str, years))}년\n'
                f'사용 메서드: {method} ({self.METHODS[method]})'
            )
        )

        # 각 연도별로 공휴일 데이터 가져오기
        total_created = 0
        total_updated = 0
        total_errors = 0

        for year in years:
            self.stdout.write(f'\n{year}년 공휴일 데이터 가져오는 중...')
            created, updated, errors = self._sync_year(
                api_key, year, method, 
                options.get('force', False),
                options.get('test', False),
                options.get('verbose', False)
            )
            total_created += created
            total_updated += updated
            total_errors += errors

        # 결과 출력
        self.stdout.write('\n' + '=' * 50)
        self.stdout.write(
            self.style.SUCCESS(
                f'동기화 완료!\n'
                f'  - 새로 생성: {total_created}개\n'
                f'  - 업데이트: {total_updated}개\n'
                f'  - 오류: {total_errors}개'
            )
        )

    def _get_years(self, options) -> List[int]:
        """동기화할 연도 목록을 반환합니다"""
        years = []

        # --year 옵션으로 지정된 연도들
        if options.get('years') and isinstance(options['years'], list):
            years.extend(options['years'])

        # --years 옵션으로 지정된 연도들 (쉼표로 구분)
        if options.get('years') and isinstance(options['years'], str):
            years.extend([int(y.strip()) for y in options['years'].split(',')])

        # 연도가 지정되지 않았으면 현재 연도와 다음 연도
        if not years:
            current_year = datetime.now().year
            years = [current_year, current_year + 1]

        return sorted(set(years))  # 중복 제거 및 정렬

    def _sync_year(self, api_key: str, year: int, method: str, force: bool = False, test_mode: bool = False, verbose: bool = False) -> tuple:
        """특정 연도의 공휴일 데이터를 동기화합니다"""
        # 완전한 URL 구성
        url = f'{self.BASE_URL}/{method}'
        
        # 파라미터 설정
        params = {
            'serviceKey': api_key,
            'solYear': str(year),
            'numOfRows': '100',
        }
        
        self.stdout.write(
            self.style.WARNING(
                f'  엔드포인트: {url}\n'
                f'  API 키 (앞 10자): {api_key[:10]}...\n'
                f'  API 키 길이: {len(api_key)}자\n'
                f'  요청 연도: {year}'
            )
        )

        try:
            headers = {
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
            }
            
            # 실제 요청 URL 확인용 (디버깅)
            from urllib.parse import urlencode
            request_url = f"{url}?{urlencode(params)}"
            self.stdout.write(
                self.style.WARNING(f'  요청 URL (serviceKey 제외): {url}?solYear={year}&numOfRows=100&serviceKey=...')
            )
            
            response = requests.get(url, params=params, headers=headers, timeout=30)
            
            # 상태 코드 로깅
            self.stdout.write(f'  HTTP 응답: {response.status_code}')
            
            # 상태 코드 확인
            if response.status_code == 401:
                self.stdout.write(
                    self.style.ERROR(
                        f'  ❌ 인증 실패 (401 Unauthorized)\n'
                        f'\n'
                        f'  확인 사항:\n'
                        f'  1. 마이페이지에서 "일반 인증키 (Decoding)" 복사 확인\n'
                        f'     (주의: "Encoding" 키가 아닌 "Decoding" 키 사용!)\n'
                        f'  2. API 활용 신청이 승인되었는지 확인\n'
                        f'  3. 올바른 API를 신청했는지 확인 (특일 정보 조회 서비스)\n'
                        f'\n'
                        f'  마이페이지: https://www.data.go.kr/mypage/authenticationkey/openApiList.do\n'
                        f'  활용신청: https://www.data.go.kr/data/15012690/openapi.do'
                    )
                )
                self._print_error_details(response)
                return (0, 0, 1)
            
            if response.status_code == 403:
                self.stdout.write(
                    self.style.ERROR(
                        f'  ❌ 접근 거부 (403 Forbidden)\n'
                        f'\n'
                        f'  확인 사항:\n'
                        f'  1. API 활용 신청 상태가 "승인"인지 확인\n'
                        f'  2. 트래픽 제한 확인 (하루 호출 한도 초과?)\n'
                        f'  3. 올바른 서비스를 신청했는지 확인\n'
                        f'\n'
                        f'  마이페이지에서 상태 확인하세요.'
                    )
                )
                self._print_error_details(response)
                return (0, 0, 1)
            
            response.raise_for_status()

            # XML 파싱
            root = ET.fromstring(response.content)
            
            # 결과 코드 확인
            result_code = root.find('.//resultCode')
            result_msg = root.find('.//resultMsg')
            
            if result_code is not None:
                code = result_code.text
                msg = result_msg.text if result_msg is not None else '알 수 없는 오류'
                
                if code != '00':
                    self.stdout.write(
                        self.style.ERROR(f'  API 오류 코드: {code}, 메시지: {msg}')
                    )
                    return (0, 0, 1)
                else:
                    self.stdout.write(
                        self.style.SUCCESS(f'  ✓ API 호출 성공 (코드: {code})')
                    )

            # 공휴일 데이터 파싱
            items = root.findall('.//item')
            if not items:
                self.stdout.write(
                    self.style.WARNING(f'  {year}년 공휴일 데이터가 없습니다.')
                )
                return (0, 0, 0)

            # 테스트 모드인 경우 데이터를 저장하지 않고 정보만 출력
            if test_mode:
                self.stdout.write(
                    self.style.SUCCESS(
                        f'  ✅ API 연결 성공!\n'
                        f'  📊 총 {len(items)}개의 공휴일 데이터를 찾았습니다.\n'
                        f'  (테스트 모드: 데이터를 저장하지 않았습니다)'
                    )
                )
                if verbose and items:
                    self.stdout.write('\n  찾은 공휴일 목록 (처음 5개):')
                    for item in items[:5]:
                        date_name = item.find('dateName')
                        locdate = item.find('locdate')
                        if date_name is not None and locdate is not None:
                            date_str = locdate.text.strip()
                            if len(date_str) == 8:
                                formatted_date = f"{date_str[:4]}-{date_str[4:6]}-{date_str[6:8]}"
                                self.stdout.write(f'    • {formatted_date} - {date_name.text}')
                return (0, 0, 0)

            created = 0
            updated = 0

            for item in items:
                try:
                    # XML에서 데이터 추출
                    date_name = item.find('dateName')
                    locdate = item.find('locdate')
                    is_holiday = item.find('isHoliday')
                    date_kind = item.find('dateKind')

                    if date_name is None or locdate is None:
                        continue

                    holiday_name = date_name.text.strip()
                    date_str = locdate.text.strip()
                    
                    # 날짜 형식 변환 (YYYYMMDD -> YYYY-MM-DD)
                    if len(date_str) == 8:
                        formatted_date = f"{date_str[:4]}-{date_str[4:6]}-{date_str[6:8]}"
                    else:
                        continue

                    # 공휴일 유형 결정
                    holiday_type = 'national'
                    if date_kind is not None:
                        kind = date_kind.text
                        if kind == '01':
                            holiday_type = 'national'
                        elif kind == '02':
                            holiday_type = 'temporary'
                        else:
                            holiday_type = 'anniversary'

                    # isHoliday 값 확인
                    is_public_holiday = True
                    if is_holiday is not None:
                        is_public_holiday = is_holiday.text == 'Y'

                    # Holiday 모델에 저장 또는 업데이트
                    holiday, created_flag = Holiday.objects.update_or_create(
                        name=holiday_name,
                        date=formatted_date,
                        defaults={
                            'holiday_type': holiday_type,
                            'is_public_holiday': is_public_holiday,
                            'description': f'{year}년 {holiday_name}',
                        }
                    )

                    if created_flag:
                        created += 1
                        self.stdout.write(
                            self.style.SUCCESS(f'    ✓ {formatted_date} {holiday_name} 생성')
                        )
                    else:
                        updated += 1
                        self.stdout.write(
                            self.style.WARNING(f'    → {formatted_date} {holiday_name} 업데이트')
                        )

                except Exception as e:
                    self.stdout.write(
                        self.style.WARNING(f'  공휴일 데이터 처리 중 오류: {e}')
                    )
                    continue

            self.stdout.write(
                self.style.SUCCESS(
                    f'  {year}년: {created}개 생성, {updated}개 업데이트'
                )
            )
            return (created, updated, 0)

        except requests.exceptions.RequestException as e:
            self.stdout.write(
                self.style.ERROR(f'  API 요청 실패: {e}')
            )
            if hasattr(e, 'response') and e.response is not None:
                self._print_error_details(e.response)
            return (0, 0, 1)
        except ET.ParseError as e:
            self.stdout.write(
                self.style.ERROR(f'  XML 파싱 실패: {e}')
            )
            self.stdout.write(
                self.style.WARNING(f'  응답 내용: {response.text[:500]}')
            )
            return (0, 0, 1)
        except Exception as e:
            self.stdout.write(
                self.style.ERROR(f'  예상치 못한 오류: {e}')
            )
            return (0, 0, 1)

    def _print_error_details(self, response):
        """응답에서 오류 상세 정보를 출력합니다"""
        self.stdout.write(
            self.style.WARNING(f'\n  === 상세 오류 정보 ===')
        )
        self.stdout.write(
            self.style.WARNING(f'  HTTP 상태: {response.status_code}')
        )
        self.stdout.write(
            self.style.WARNING(f'  응답 URL: {response.url}')
        )
        
        try:
            # XML 응답 파싱 시도
            error_root = ET.fromstring(response.content)
            result_code = error_root.find('.//resultCode')
            result_msg = error_root.find('.//resultMsg')
            
            if result_code is not None:
                self.stdout.write(
                    self.style.ERROR(f'  결과 코드: {result_code.text}')
                )
            if result_msg is not None:
                self.stdout.write(
                    self.style.ERROR(f'  오류 메시지: {result_msg.text}')
                )
            
            # XML 전체 구조 출력 (디버깅용)
            import xml.dom.minidom
            try:
                dom = xml.dom.minidom.parseString(response.content)
                pretty_xml = dom.toprettyxml(indent="  ")
                self.stdout.write(
                    self.style.WARNING(f'\n  XML 응답 (처음 500자):\n{pretty_xml[:500]}')
                )
            except:
                pass
                
        except ET.ParseError as e:
            # XML 파싱 실패 시 텍스트로 출력
            self.stdout.write(
                self.style.WARNING(f'  XML 파싱 실패: {e}')
            )
            if response.text:
                text = response.text[:500]
                self.stdout.write(
                    self.style.WARNING(f'  응답 내용 (텍스트):\n{text}')
                )
            if response.content:
                content = response.content[:500].decode('utf-8', errors='ignore')
                self.stdout.write(
                    self.style.WARNING(f'  응답 내용 (바이너리):\n{content}')
                )
        
        self.stdout.write(
            self.style.WARNING(f'  ==================\n')
        )