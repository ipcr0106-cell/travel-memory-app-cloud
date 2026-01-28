"""
여행 코스 플래너 모듈
카카오맵 API, OpenWeather API를 활용한 여행 코스 추천
"""

import os
import requests
from typing import Optional, List, Dict, Tuple
from datetime import datetime, timedelta
import streamlit as st
from dotenv import load_dotenv

load_dotenv()


def get_kakao_api_key() -> Optional[str]:
    """카카오 API 키 가져오기 (세션 또는 환경변수)"""
    api_key = st.session_state.get('kakao_api_key', '')
    if not api_key:
        api_key = os.getenv('KAKAO_REST_API_KEY', '')
    return api_key if api_key else None


def get_openweather_api_key() -> Optional[str]:
    """OpenWeather API 키 가져오기 (세션 또는 환경변수)"""
    api_key = st.session_state.get('openweather_api_key', '')
    if not api_key:
        api_key = os.getenv('OPENWEATHER_API_KEY', '')
    return api_key if api_key else None


def get_weather_forecast(lat: float, lng: float, days: int = 5) -> Optional[Dict]:
    """
    OpenWeather API로 날씨 예보 가져오기
    
    Args:
        lat: 위도
        lng: 경도
        days: 예보 일수 (최대 5일)
    
    Returns:
        날씨 정보 딕셔너리
    """
    api_key = get_openweather_api_key()
    if not api_key:
        return None
    
    try:
        # 5일 예보 API (3시간 간격)
        url = f"https://api.openweathermap.org/data/2.5/forecast"
        params = {
            "lat": lat,
            "lon": lng,
            "appid": api_key,
            "units": "metric",
            "lang": "kr"
        }
        
        response = requests.get(url, params=params, timeout=10)
        response.raise_for_status()
        data = response.json()
        
        # 일별로 정리
        daily_weather = {}
        for item in data.get('list', []):
            dt = datetime.fromtimestamp(item['dt'])
            date_str = dt.strftime('%Y-%m-%d')
            
            if date_str not in daily_weather:
                daily_weather[date_str] = {
                    'date': date_str,
                    'temps': [],
                    'weather': [],
                    'humidity': [],
                    'wind_speed': [],
                    'rain_prob': []
                }
            
            daily_weather[date_str]['temps'].append(item['main']['temp'])
            daily_weather[date_str]['weather'].append(item['weather'][0])
            daily_weather[date_str]['humidity'].append(item['main']['humidity'])
            daily_weather[date_str]['wind_speed'].append(item['wind']['speed'])
            if 'pop' in item:
                daily_weather[date_str]['rain_prob'].append(item['pop'] * 100)
        
        # 일별 요약 생성
        result = []
        for date_str, info in list(daily_weather.items())[:days]:
            temps = info['temps']
            weather_list = info['weather']
            
            # 가장 빈번한 날씨 선택
            weather_main = max(set([w['main'] for w in weather_list]), 
                              key=[w['main'] for w in weather_list].count)
            weather_desc = [w['description'] for w in weather_list if w['main'] == weather_main][0]
            weather_icon = [w['icon'] for w in weather_list if w['main'] == weather_main][0]
            
            result.append({
                'date': date_str,
                'temp_min': round(min(temps), 1),
                'temp_max': round(max(temps), 1),
                'temp_avg': round(sum(temps) / len(temps), 1),
                'weather_main': weather_main,
                'weather_desc': weather_desc,
                'weather_icon': weather_icon,
                'humidity': round(sum(info['humidity']) / len(info['humidity'])),
                'wind_speed': round(sum(info['wind_speed']) / len(info['wind_speed']), 1),
                'rain_prob': round(max(info['rain_prob'])) if info['rain_prob'] else 0
            })
        
        return {
            'city': data.get('city', {}).get('name', ''),
            'forecasts': result
        }
    
    except Exception as e:
        print(f"날씨 정보 가져오기 오류: {e}")
        return None


def get_current_weather(lat: float, lng: float) -> Optional[Dict]:
    """현재 날씨 가져오기"""
    api_key = get_openweather_api_key()
    if not api_key:
        return None
    
    try:
        url = "https://api.openweathermap.org/data/2.5/weather"
        params = {
            "lat": lat,
            "lon": lng,
            "appid": api_key,
            "units": "metric",
            "lang": "kr"
        }
        
        response = requests.get(url, params=params, timeout=10)
        response.raise_for_status()
        data = response.json()
        
        return {
            'temp': round(data['main']['temp'], 1),
            'feels_like': round(data['main']['feels_like'], 1),
            'humidity': data['main']['humidity'],
            'weather_main': data['weather'][0]['main'],
            'weather_desc': data['weather'][0]['description'],
            'weather_icon': data['weather'][0]['icon'],
            'wind_speed': round(data['wind']['speed'], 1)
        }
    
    except Exception as e:
        print(f"현재 날씨 가져오기 오류: {e}")
        return None


def get_driving_route(start: Tuple[float, float], end: Tuple[float, float]) -> Optional[Dict]:
    """
    카카오 모빌리티 API로 자동차 경로 정보 가져오기
    
    Args:
        start: (경도, 위도) 출발지
        end: (경도, 위도) 도착지
    
    Returns:
        경로 정보 (거리, 시간, 경로 좌표)
    """
    api_key = get_kakao_api_key()
    if not api_key:
        return None
    
    try:
        url = "https://apis-navi.kakaomobility.com/v1/directions"
        headers = {
            "Authorization": f"KakaoAK {api_key}"
        }
        params = {
            "origin": f"{start[0]},{start[1]}",  # 경도,위도
            "destination": f"{end[0]},{end[1]}",
            "summary": "true"
        }
        
        response = requests.get(url, headers=headers, params=params, timeout=10)
        response.raise_for_status()
        data = response.json()
        
        if data.get('routes') and len(data['routes']) > 0:
            route = data['routes'][0]
            summary = route.get('summary', {})
            
            # 경로 좌표 추출
            path_coords = []
            for section in route.get('sections', []):
                for road in section.get('roads', []):
                    vertexes = road.get('vertexes', [])
                    for i in range(0, len(vertexes), 2):
                        if i + 1 < len(vertexes):
                            path_coords.append({
                                'lng': vertexes[i],
                                'lat': vertexes[i + 1]
                            })
            
            return {
                'distance': summary.get('distance', 0),  # 미터
                'duration': summary.get('duration', 0),  # 초
                'path': path_coords
            }
        
        return None
    
    except Exception as e:
        print(f"경로 정보 가져오기 오류: {e}")
        return None


def get_walking_time_estimate(distance_m: float) -> int:
    """도보 시간 추정 (분)"""
    # 평균 보행 속도: 4km/h = 약 67m/분
    return max(1, int(distance_m / 67))


def get_public_transit_estimate(distance_m: float) -> int:
    """대중교통 시간 추정 (분) - 간단한 추정"""
    # 평균 속도 약 25km/h + 대기시간 고려
    base_time = distance_m / 1000 / 25 * 60
    wait_time = 10  # 평균 대기시간
    return max(5, int(base_time + wait_time))


def format_duration(seconds: int) -> str:
    """시간 포맷팅"""
    if seconds < 60:
        return f"{seconds}초"
    elif seconds < 3600:
        return f"{seconds // 60}분"
    else:
        hours = seconds // 3600
        minutes = (seconds % 3600) // 60
        return f"{hours}시간 {minutes}분"


def format_distance(meters: int) -> str:
    """거리 포맷팅"""
    if meters < 1000:
        return f"{meters}m"
    else:
        return f"{meters / 1000:.1f}km"


def get_weather_emoji(weather_main: str) -> str:
    """날씨에 맞는 이모지 반환"""
    weather_emojis = {
        'Clear': '☀️',
        'Clouds': '☁️',
        'Rain': '🌧️',
        'Drizzle': '🌦️',
        'Thunderstorm': '⛈️',
        'Snow': '❄️',
        'Mist': '🌫️',
        'Fog': '🌫️',
        'Haze': '🌫️'
    }
    return weather_emojis.get(weather_main, '🌤️')


def get_weather_recommendation(weather_main: str, temp: float, rain_prob: float) -> str:
    """날씨에 따른 추천 메시지"""
    recommendations = []
    
    if rain_prob >= 60:
        recommendations.append("우산을 챙기세요!")
    elif rain_prob >= 30:
        recommendations.append("우산을 준비해두세요.")
    
    if weather_main in ['Rain', 'Drizzle', 'Thunderstorm']:
        recommendations.append("실내 활동 위주로 계획하세요.")
    elif weather_main == 'Snow':
        recommendations.append("미끄럼에 주의하세요.")
    elif weather_main == 'Clear' and temp > 30:
        recommendations.append("더위에 주의하고 충분히 수분 섭취하세요.")
    elif temp < 5:
        recommendations.append("따뜻하게 입으세요.")
    
    return " ".join(recommendations) if recommendations else "여행하기 좋은 날씨예요!"


def calculate_haversine_distance(lat1: float, lng1: float, lat2: float, lng2: float) -> float:
    """두 좌표 사이의 직선 거리 계산 (km)"""
    import math
    
    R = 6371  # 지구 반경 (km)
    
    lat1_rad = math.radians(lat1)
    lat2_rad = math.radians(lat2)
    delta_lat = math.radians(lat2 - lat1)
    delta_lng = math.radians(lng2 - lng1)
    
    a = math.sin(delta_lat / 2) ** 2 + \
        math.cos(lat1_rad) * math.cos(lat2_rad) * math.sin(delta_lng / 2) ** 2
    c = 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))
    
    return R * c


def optimize_route_nearest_neighbor(places: List[Dict], start_index: int = 0) -> List[Dict]:
    """
    최근접 이웃 알고리즘으로 경로 최적화
    가장 가까운 장소부터 순서대로 방문
    
    Args:
        places: [{'lat': float, 'lng': float, 'name': str, ...}, ...]
        start_index: 시작 장소 인덱스
    
    Returns:
        최적화된 순서의 장소 리스트
    """
    if len(places) <= 2:
        return places
    
    remaining = places.copy()
    optimized = [remaining.pop(start_index)]
    
    while remaining:
        current = optimized[-1]
        nearest_idx = 0
        nearest_dist = float('inf')
        
        for i, place in enumerate(remaining):
            dist = calculate_haversine_distance(
                current['lat'], current['lng'],
                place['lat'], place['lng']
            )
            if dist < nearest_dist:
                nearest_dist = dist
                nearest_idx = i
        
        optimized.append(remaining.pop(nearest_idx))
    
    return optimized


def optimize_route_for_days(places: List[Dict], num_days: int) -> List[List[Dict]]:
    """
    여러 날에 걸친 여행을 위한 경로 최적화
    장소들을 일자별로 나누고 각 일자 내에서 최적화
    
    Args:
        places: 전체 장소 리스트
        num_days: 여행 일수
    
    Returns:
        일자별로 나눈 최적화된 장소 리스트
    """
    if not places:
        return []
    
    # 먼저 전체 경로 최적화
    optimized_all = optimize_route_nearest_neighbor(places)
    
    # 일자별로 균등 분배
    places_per_day = max(1, len(optimized_all) // num_days)
    
    daily_routes = []
    for day in range(num_days):
        start_idx = day * places_per_day
        if day == num_days - 1:
            # 마지막 날은 나머지 모두
            day_places = optimized_all[start_idx:]
        else:
            day_places = optimized_all[start_idx:start_idx + places_per_day]
        
        if day_places:
            daily_routes.append(day_places)
    
    return daily_routes


def calculate_total_distance(places: List[Dict]) -> float:
    """경로의 총 거리 계산 (km)"""
    total = 0
    for i in range(len(places) - 1):
        total += calculate_haversine_distance(
            places[i]['lat'], places[i]['lng'],
            places[i+1]['lat'], places[i+1]['lng']
        )
    return round(total, 2)


def estimate_travel_time(distance_km: float, transport: str = "car") -> int:
    """
    이동 시간 추정 (분)
    
    Args:
        distance_km: 거리 (km)
        transport: 이동수단 (car, public, walk)
    """
    # 평균 속도 (km/h)
    speeds = {
        "car": 40,      # 시내 평균
        "public": 25,   # 대중교통 (환승 대기 포함)
        "walk": 4       # 도보
    }
    
    speed = speeds.get(transport, 40)
    time_hours = distance_km / speed
    time_minutes = int(time_hours * 60)
    
    # 대중교통은 환승 대기시간 추가
    if transport == "public":
        time_minutes += 10
    
    return max(5, time_minutes)


def create_kakao_map_html(
    places: List[Dict],
    routes: List[Dict] = None,
    center_lat: float = None,
    center_lng: float = None,
    kakao_js_key: str = ""
) -> str:
    """
    카카오맵 HTML 생성 (마커 + 폴리라인)
    
    Args:
        places: [{'lat': float, 'lng': float, 'name': str, 'order': int, 'time': str}, ...]
        routes: [{'path': [{'lat': float, 'lng': float}, ...]}, ...]
        center_lat, center_lng: 지도 중심점
        kakao_js_key: 카카오 JavaScript 키
    """
    if not places:
        return "<p>표시할 장소가 없습니다.</p>"
    
    # 중심점 계산
    if center_lat is None or center_lng is None:
        center_lat = sum(p['lat'] for p in places) / len(places)
        center_lng = sum(p['lng'] for p in places) / len(places)
    
    # 마커 데이터 JSON
    import json
    markers_json = json.dumps(places, ensure_ascii=False)
    
    # 경로 데이터 JSON
    routes_json = json.dumps(routes or [], ensure_ascii=False)
    
    html = f"""
    <!DOCTYPE html>
    <html>
    <head>
        <meta charset="utf-8">
        <script src="https://dapi.kakao.com/v2/maps/sdk.js?appkey={kakao_js_key}"></script>
        <style>
            * {{ margin: 0; padding: 0; box-sizing: border-box; }}
            #map {{ width: 100%; height: 100%; }}
            .marker-label {{
                background: white;
                border: 2px solid #B8956B;
                border-radius: 20px;
                padding: 4px 10px;
                font-size: 12px;
                font-weight: 600;
                color: #5C4B3A;
                box-shadow: 0 2px 6px rgba(0,0,0,0.15);
                white-space: nowrap;
            }}
            .marker-number {{
                background: linear-gradient(135deg, #B8956B 0%, #9B7B5B 100%);
                color: white;
                width: 28px;
                height: 28px;
                border-radius: 50%;
                display: flex;
                align-items: center;
                justify-content: center;
                font-size: 14px;
                font-weight: 700;
                box-shadow: 0 2px 8px rgba(0,0,0,0.2);
                border: 2px solid white;
            }}
        </style>
    </head>
    <body>
        <div id="map"></div>
        <script>
            const places = {markers_json};
            const routes = {routes_json};
            
            const map = new kakao.maps.Map(document.getElementById('map'), {{
                center: new kakao.maps.LatLng({center_lat}, {center_lng}),
                level: 7
            }});
            
            const bounds = new kakao.maps.LatLngBounds();
            
            // 마커 생성
            places.forEach((place, index) => {{
                const position = new kakao.maps.LatLng(place.lat, place.lng);
                bounds.extend(position);
                
                // 번호 마커
                const content = `
                    <div class="marker-number">${{place.order || index + 1}}</div>
                `;
                
                const overlay = new kakao.maps.CustomOverlay({{
                    position: position,
                    content: content,
                    yAnchor: 1.3
                }});
                overlay.setMap(map);
                
                // 장소명 라벨
                if (place.name) {{
                    const labelContent = `
                        <div class="marker-label">${{place.name}}</div>
                    `;
                    const label = new kakao.maps.CustomOverlay({{
                        position: position,
                        content: labelContent,
                        yAnchor: 2.5
                    }});
                    label.setMap(map);
                }}
            }});
            
            // 경로 폴리라인 그리기
            if (routes.length > 0) {{
                routes.forEach((route, routeIndex) => {{
                    if (route.path && route.path.length > 0) {{
                        const linePath = route.path.map(p => new kakao.maps.LatLng(p.lat, p.lng));
                        
                        const polyline = new kakao.maps.Polyline({{
                            path: linePath,
                            strokeWeight: 4,
                            strokeColor: '#B8956B',
                            strokeOpacity: 0.8,
                            strokeStyle: 'solid'
                        }});
                        polyline.setMap(map);
                    }}
                }});
            }} else {{
                // 경로 API 결과가 없으면 마커들을 직선으로 연결
                if (places.length > 1) {{
                    const linePath = places.map(p => new kakao.maps.LatLng(p.lat, p.lng));
                    
                    const polyline = new kakao.maps.Polyline({{
                        path: linePath,
                        strokeWeight: 3,
                        strokeColor: '#B8956B',
                        strokeOpacity: 0.6,
                        strokeStyle: 'shortdash'
                    }});
                    polyline.setMap(map);
                }}
            }}
            
            // 모든 마커가 보이도록 지도 범위 조정
            if (places.length > 0) {{
                map.setBounds(bounds);
            }}
        </script>
    </body>
    </html>
    """
    
    return html