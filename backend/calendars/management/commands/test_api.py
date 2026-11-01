"""
공공데이터포털 API를 테스트하는 간단한 스크립트
API 키가 정상 작동하는지 확인하세요.

사용법:
    python test_api.py
"""

import requests
import xml.etree.ElementTree as ET

# 여기에 마이페이지에서 복사한 일반 인증키(Decoding)를 붙여넣으세요
API_KEY = "여기에_일반인증키_Decoding_붙여넣기"

def test_api():
    """API 테스트 함수"""
    url = "http://apis.data.go.kr/B090041/openapi/service/SpcdeInfoService/getHoliDeInfo"
    
    params = {
        'serviceKey': API_KEY,
        'solYear': '2025',
        'numOfRows': '100',
    }
    
    print("=" * 60)
    print("공공데이터포털 API 테스트")
    print("=" * 60)
    print(f"요청 URL: {url}")
    print(f"API 키 (앞 10자): {API_KEY[:10]}...")
    print(f"요청 연도: 2025")
    print()
    
    try:
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        }
        
        print("API 요청 중...")
        response = requests.get(url, params=params, headers=headers, timeout=30)
        
        print(f"✓ HTTP 상태 코드: {response.status_code}")
        print()
        
        if response.status_code == 200:
            # XML 파싱
            root = ET.fromstring(response.content)
            
            # 결과 코드 확인
            result_code = root.find('.//resultCode')
            result_msg = root.find('.//resultMsg')
            
            if result_code is not None:
                print(f"결과 코드: {result_code.text}")
                print(f"결과 메시지: {result_msg.text if result_msg is not None else 'N/A'}")
                print()
                
                if result_code.text == '00':
                    print("✅ API 호출 성공!")
                    print()
                    
                    # 공휴일 데이터 파싱
                    items = root.findall('.//item')
                    print(f"총 {len(items)}개의 공휴일 데이터를 찾았습니다.")
                    print()
                    
                    if items:
                        print("=" * 60)
                        print("2025년 공휴일 목록:")
                        print("=" * 60)
                        for item in items[:5]:  # 처음 5개만 출력
                            date_name = item.find('dateName')
                            locdate = item.find('locdate')
                            is_holiday = item.find('isHoliday')
                            
                            if date_name is not None and locdate is not None:
                                date_str = locdate.text
                                formatted_date = f"{date_str[:4]}-{date_str[4:6]}-{date_str[6:8]}"
                                holiday_flag = is_holiday.text if is_holiday is not None else 'N/A'
                                print(f"  • {formatted_date} - {date_name.text} (공휴일: {holiday_flag})")
                        
                        if len(items) > 5:
                            print(f"  ... 외 {len(items) - 5}개")
                        print()
                        print("=" * 60)
                        print("✅ 테스트 완료! API가 정상적으로 작동합니다.")
                        print("이제 manage.py sync_holidays 명령어를 사용할 수 있습니다.")
                        print("=" * 60)
                else:
                    print(f"❌ API 오류: {result_msg.text if result_msg is not None else '알 수 없는 오류'}")
        
        elif response.status_code == 401:
            print("❌ 401 Unauthorized 오류")
            print()
            print("가능한 원인:")
            print("  1. API 키가 잘못되었습니다")
            print("  2. '일반 인증키 (Encoding)'를 사용했습니다")
            print("     → '일반 인증키 (Decoding)'를 사용하세요!")
            print("  3. API 활용 신청이 승인되지 않았습니다")
            print()
            print("해결 방법:")
            print("  1. 마이페이지에서 '일반 인증키 (Decoding)' 복사")
            print("  2. 이 스크립트의 API_KEY에 붙여넣기")
            print()
            print("응답 내용:")
            print(response.text[:500])
        
        elif response.status_code == 403:
            print("❌ 403 Forbidden 오류")
            print()
            print("가능한 원인:")
            print("  1. API 활용 신청이 아직 승인되지 않았습니다")
            print("  2. 트래픽 제한에 걸렸습니다")
            print()
            print("해결 방법:")
            print("  1. 마이페이지에서 '한국천문연구원_특일 정보' 상태 확인")
            print("  2. 상태가 '승인 대기'면 승인될 때까지 기다리세요")
            print("  3. 이미 승인되었다면 잠시 후 다시 시도하세요")
            print()
            print("응답 내용:")
            print(response.text[:500])
        
        else:
            print(f"❌ 예상치 못한 HTTP 오류: {response.status_code}")
            print()
            print("응답 내용:")
            print(response.text[:500])
    
    except requests.exceptions.RequestException as e:
        print(f"❌ 네트워크 오류: {e}")
    except ET.ParseError as e:
        print(f"❌ XML 파싱 오류: {e}")
        print()
        print("응답 내용 (처음 500자):")
        print(response.text[:500])
    except Exception as e:
        print(f"❌ 예상치 못한 오류: {e}")

if __name__ == "__main__":
    if API_KEY == "여기에_일반인증키_Decoding_붙여넣기":
        print("=" * 60)
        print("⚠️  API 키를 설정해주세요!")
        print("=" * 60)
        print()
        print("1. https://www.data.go.kr/mypage/authenticationkey/openApiList.do")
        print("   위 링크에서 마이페이지로 이동하세요")
        print()
        print("2. '한국천문연구원_특일 정보' 찾기")
        print()
        print("3. '일반 인증키 (Decoding)' 복사")
        print("   (주의: 'Encoding' 말고 'Decoding'!)")
        print()
        print("4. 이 스크립트 상단의 API_KEY에 붙여넣기")
        print()
        print("=" * 60)
    else:
        test_api()