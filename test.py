import requests

def get_location_by_address(address_name, api_key):
    url = "https://dapi.kakao.com/v2/local/search/address.json"
    headers = {"Authorization": f"KakaoAK {api_key}"}
    params = {"query": address_name}
    
    try:
        response = requests.get(url, headers=headers, params=params)
        if response.status_code == 200:
            data = response.json()
            if data['documents']:
          
                place = data['documents'][0]
                
                return {
                    "success": True,
                    "address": place['address_name'],
                    "latitude": place['y'],   # 위도
                    "longitude": place['x']   # 경도
                }
            else:
                return {"success": False, "message": "검색 결과가 없습니다."}
        else:
            return {"success": False, "message": f"API 요청 실패 ({response.status_code})"}
    except Exception as e:
        return {"success": False, "message": f"오류 발생: {str(e)}"}

# def get_weather(lat, lon):
#     url = (
#         f"https://api.open-meteo.com/v1/forecast"
#         f"?latitude={lat}&longitude={lon}&current_weather=true"
#     )

#     response = requests.get(url)
#     data = response.json()

#     if "current_weather" not in data:
#         return None

#     code = data["current_weather"]["weathercode"]

#     weather = {
#         "temp": data["current_weather"]["temperature"],
#         "windspeed": data["current_weather"]["windspeed"],
#         "weathercode": code,
        
#     }

#     return weather
# KAKAO_REST_API_KEY = "8604ebe13fe641fae154279cfe82a3ff"
# if __name__ == "__main__":
#     print("프로그램 시작")


    

#     search_query = "부산광역시" 
    
#     result = get_location_by_address(search_query, KAKAO_REST_API_KEY)

#     if result["success"]:
#         lat = result["latitude"]
#         lon = result["longitude"]

#         get_weather(lat,lon)
#     else:
#         print(result["message"])
    
   

import requests

def get_weather(lat, lon):
    url = (
        f"https://api.open-meteo.com/v1/forecast"
        f"?latitude={lat}&longitude={lon}&current_weather=true"
    )

    try:
        print("날씨 API 요청 중...")

        response = requests.get(url)

        print("상태 코드:", response.status_code)
        print("응답 내용:", response.text)

        data = response.json()

        if "current_weather" not in data:
            return None

        code = data["current_weather"]["weathercode"]

        weather = {
            "temp": data["current_weather"]["temperature"],
            "windspeed": data["current_weather"]["windspeed"],
            "weathercode": code,
        }

        return weather

    except Exception as e:
        print("오류 발생:", e)
        return None


if __name__ == "__main__":
    print("프로그램 시작")

    # 부산 좌표 예시
    lat = 35.1796
    lon = 129.0756

    weather = get_weather(lat, lon)

    print("최종 날씨 결과:", weather)

    if weather:
        print("온도:", weather["temp"])
        print("풍속:", weather["windspeed"])
        print("날씨 코드:", weather["weathercode"])
    else:
        print("날씨 정보를 가져오지 못했습니다.")    