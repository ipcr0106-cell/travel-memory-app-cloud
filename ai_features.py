"""
AI 기능 모듈
OpenAI API를 활용한 다양한 기능
"""

import os
import base64
import tempfile
from typing import Optional, List, Dict
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()


def get_openai_client():
    """OpenAI 클라이언트 반환 (세션 또는 환경변수에서 키 가져오기)"""
    import streamlit as st
    
    # 1순위: 세션에 저장된 사용자 입력 키
    api_key = st.session_state.get('openai_api_key', '')
    
    # 2순위: 환경변수 (서버 설정)
    if not api_key:
        api_key = os.getenv('OPENAI_API_KEY', '')
    
    if api_key:
        return OpenAI(api_key=api_key)
    return None


def is_ai_available() -> bool:
    """AI 기능 사용 가능 여부"""
    return get_openai_client() is not None


def generate_diary_from_image(image_base64: str, location_name: str = "") -> Optional[str]:
    """
    🪄 사진을 분석해서 일기 초안 자동 생성
    """
    client = get_openai_client()
    if not client:
        return None
    
    try:
        location_hint = f"이 사진은 '{location_name}'에서 촬영되었습니다." if location_name else ""
        
        response = client.chat.completions.create(
            model="gpt-4o",
            messages=[
                {
                    "role": "system",
                    "content": """당신은 여행 일기 작성을 도와주는 AI입니다. 
                    사진을 보고 그 순간의 감성과 분위기를 담은 짧은 일기를 작성해주세요.
                    - 1인칭 시점으로 작성
                    - 감성적이고 따뜻한 톤
                    - 3-5문장 정도로 간결하게
                    - 구체적인 디테일 포함"""
                },
                {
                    "role": "user",
                    "content": [
                        {
                            "type": "text",
                            "text": f"이 여행 사진을 보고 일기를 작성해주세요. {location_hint}"
                        },
                        {
                            "type": "image_url",
                            "image_url": {
                                "url": f"data:image/jpeg;base64,{image_base64}",
                                "detail": "low"
                            }
                        }
                    ]
                }
            ],
            max_tokens=300
        )
        
        return response.choices[0].message.content
    
    except Exception as e:
        print(f"AI 일기 생성 오류: {e}")
        return None


def generate_tags_from_image(image_base64: str) -> List[str]:
    """
    🏷️ 사진을 분석해서 태그 자동 생성
    """
    client = get_openai_client()
    if not client:
        return []
    
    try:
        response = client.chat.completions.create(
            model="gpt-4o",
            messages=[
                {
                    "role": "system",
                    "content": """사진을 분석하여 관련 태그를 생성합니다.
                    - 장소 유형 (해변, 산, 도시, 카페 등)
                    - 활동 (식사, 산책, 관광 등)  
                    - 분위기 (평화로운, 활기찬, 로맨틱 등)
                    - 날씨/시간 (맑은날, 석양, 밤 등)
                    쉼표로 구분된 한글 태그 5-7개만 출력하세요."""
                },
                {
                    "role": "user",
                    "content": [
                        {"type": "text", "text": "이 사진의 태그를 생성해주세요."},
                        {
                            "type": "image_url",
                            "image_url": {
                                "url": f"data:image/jpeg;base64,{image_base64}",
                                "detail": "low"
                            }
                        }
                    ]
                }
            ],
            max_tokens=100
        )
        
        tags_text = response.choices[0].message.content
        tags = [tag.strip() for tag in tags_text.split(',')]
        return tags[:7]  # 최대 7개
    
    except Exception as e:
        print(f"태그 생성 오류: {e}")
        return []


def improve_diary_text(original_text: str) -> Optional[str]:
    """
    ✨ 일기 문장 다듬기/보정
    """
    client = get_openai_client()
    if not client:
        return None
    
    try:
        response = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[
                {
                    "role": "system",
                    "content": """여행 일기를 더 감성적이고 읽기 좋게 다듬어주세요.
                    - 원래 내용과 의미는 유지
                    - 문장을 자연스럽게 다듬기
                    - 맞춤법/문법 교정
                    - 너무 많이 바꾸지 않기"""
                },
                {
                    "role": "user",
                    "content": f"다음 일기를 다듬어주세요:\n\n{original_text}"
                }
            ],
            max_tokens=500
        )
        
        return response.choices[0].message.content
    
    except Exception as e:
        print(f"일기 다듬기 오류: {e}")
        return None


def generate_travel_summary(memories: List[dict]) -> Optional[str]:
    """
    📖 여행 전체 요약 스토리 생성
    """
    client = get_openai_client()
    if not client or not memories:
        return None
    
    try:
        # 메모리 정보 정리
        memories_text = "\n".join([
            f"- {m.get('location_name', '알 수 없는 장소')}: {m.get('content', '')[:100]}"
            for m in memories[:20]  # 최대 20개
        ])
        
        response = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[
                {
                    "role": "system",
                    "content": """여러 여행 기록을 바탕으로 전체 여행을 요약하는 
                    감성적인 글을 작성해주세요. 마치 여행 에세이처럼요.
                    - 여행의 흐름과 하이라이트 포함
                    - 감성적이고 회고적인 톤
                    - 200-300자 정도"""
                },
                {
                    "role": "user",
                    "content": f"다음 여행 기록들을 요약해주세요:\n\n{memories_text}"
                }
            ],
            max_tokens=500
        )
        
        return response.choices[0].message.content
    
    except Exception as e:
        print(f"여행 요약 생성 오류: {e}")
        return None


def identify_location_from_image(image_base64: str) -> Optional[str]:
    """
    📍 사진 속 장소 추측
    """
    client = get_openai_client()
    if not client:
        return None
    
    try:
        response = client.chat.completions.create(
            model="gpt-4o",
            messages=[
                {
                    "role": "system",
                    "content": """사진을 보고 촬영 장소를 추측해주세요.
                    - 구체적인 장소명이 보이면 그대로 말해주세요
                    - 모르겠으면 장소 유형만 (예: 해변, 카페, 공원)
                    - 간단하게 한 줄로 답변"""
                },
                {
                    "role": "user",
                    "content": [
                        {"type": "text", "text": "이 사진은 어디에서 찍은 것 같나요?"},
                        {
                            "type": "image_url",
                            "image_url": {
                                "url": f"data:image/jpeg;base64,{image_base64}",
                                "detail": "low"
                            }
                        }
                    ]
                }
            ],
            max_tokens=50
        )
        
        return response.choices[0].message.content
    
    except Exception as e:
        print(f"장소 인식 오류: {e}")
        return None


def transcribe_voice_to_text(audio_bytes: bytes, file_extension: str = "wav") -> Optional[str]:
    """
    🎤 음성을 텍스트로 변환 (Whisper API)
    """
    client = get_openai_client()
    if not client:
        return None
    
    try:
        # 임시 파일로 저장
        with tempfile.NamedTemporaryFile(suffix=f".{file_extension}", delete=False) as tmp_file:
            tmp_file.write(audio_bytes)
            tmp_file_path = tmp_file.name
        
        # Whisper API로 변환
        with open(tmp_file_path, "rb") as audio_file:
            transcript = client.audio.transcriptions.create(
                model="whisper-1",
                file=audio_file,
                language="ko",
                response_format="text"
            )
        
        # 임시 파일 삭제
        os.unlink(tmp_file_path)
        
        return transcript
    
    except Exception as e:
        print(f"음성 변환 오류: {e}")
        return None


def enhance_voice_diary(transcript: str, location_name: str = "") -> Optional[str]:
    """
    🎤 음성 변환된 텍스트를 일기 형식으로 다듬기
    """
    client = get_openai_client()
    if not client or not transcript:
        return None
    
    try:
        location_hint = f"(장소: {location_name})" if location_name else ""
        
        response = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[
                {
                    "role": "system",
                    "content": """음성으로 녹음한 여행 일기를 자연스러운 글로 다듬어주세요.
                    - 말투를 글말로 변환
                    - 구어체 표현을 문어체로 자연스럽게
                    - 의미는 그대로 유지
                    - 감성적인 톤 유지
                    - 너무 많이 바꾸지 않기"""
                },
                {
                    "role": "user",
                    "content": f"다음 음성 일기를 다듬어주세요 {location_hint}:\n\n{transcript}"
                }
            ],
            max_tokens=500
        )
        
        return response.choices[0].message.content
    
    except Exception as e:
        print(f"음성 일기 다듬기 오류: {e}")
        return None


def analyze_travel_style(memories: List[Dict]) -> Optional[Dict]:
    """
    🧭 여행 스타일 분석
    기록들을 분석해서 사용자의 여행 스타일을 파악
    """
    client = get_openai_client()
    if not client or not memories or len(memories) < 3:
        return None
    
    try:
        # 분석용 데이터 준비
        memories_data = []
        for m in memories[:30]:  # 최대 30개
            memories_data.append({
                "location": m.get('location_name', ''),
                "content": m.get('content', '')[:150],
                "tags": m.get('tags', [])
            })
        
        response = client.chat.completions.create(
            model="gpt-4o",
            messages=[
                {
                    "role": "system",
                    "content": """여행 기록들을 분석해서 사용자의 여행 스타일을 파악해주세요.
                    
반드시 아래 JSON 형식으로만 답변하세요:
{
    "travel_type": "여행 유형 (예: 미식 탐험가, 자연 힐링러, 문화 탐방가, 액티비티 러버, 카페 투어러, 사진 작가형, 도시 산책가 등)",
    "travel_type_emoji": "여행 유형을 나타내는 이모지 1개",
    "keywords": ["특징 키워드 3-5개"],
    "preferred_places": "선호하는 장소 유형 설명 (1-2문장)",
    "travel_pattern": "여행 패턴 설명 (1-2문장)",
    "recommendation": "다음 여행지 추천 (1-2문장)",
    "fun_fact": "재미있는 인사이트 하나 (예: '카페를 정말 좋아하시네요! 전체 기록의 40%가 카페입니다')"
}"""
                },
                {
                    "role": "user",
                    "content": f"다음 여행 기록들을 분석해주세요:\n\n{memories_data}"
                }
            ],
            max_tokens=600,
            response_format={"type": "json_object"}
        )
        
        import json
        result = json.loads(response.choices[0].message.content)
        return result
    
    except Exception as e:
        print(f"여행 스타일 분석 오류: {e}")
        return None


def generate_monthly_summary(memories: List[Dict], year: int, month: int) -> Optional[str]:
    """
    📅 월별 여행 요약
    """
    client = get_openai_client()
    if not client or not memories:
        return None
    
    try:
        # 해당 월의 기록만 필터링
        month_memories = []
        for m in memories:
            taken_at = m.get('taken_at') or m.get('created_at')
            if taken_at:
                if isinstance(taken_at, str):
                    from datetime import datetime
                    try:
                        taken_at = datetime.fromisoformat(taken_at)
                    except:
                        continue
                if taken_at.year == year and taken_at.month == month:
                    month_memories.append(m)
        
        if not month_memories:
            return None
        
        memories_text = "\n".join([
            f"- {m.get('location_name', '알 수 없는 장소')}: {m.get('content', '')[:80]}"
            for m in month_memories
        ])
        
        response = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[
                {
                    "role": "system",
                    "content": f"""이것은 {year}년 {month}월의 여행 기록입니다.
                    이 달의 여행을 요약하는 따뜻한 회고 글을 작성해주세요.
                    - 그 달의 특별한 순간들 언급
                    - 계절감 반영
                    - 감성적이고 회고적인 톤
                    - 150-200자"""
                },
                {
                    "role": "user",
                    "content": f"다음 기록들로 월간 요약을 작성해주세요:\n\n{memories_text}"
                }
            ],
            max_tokens=300
        )
        
        return response.choices[0].message.content
    
    except Exception as e:
        print(f"월별 요약 오류: {e}")
        return None


def generate_travel_course(
    duration: str,
    transport: str = "car",
    preferences: str = "",
    weather_info: Optional[Dict] = None
) -> Optional[Dict]:
    """
    🗺️ AI 기반 여행 코스 추천
    OpenAI가 트렌디한 장소들을 찾아서 최적의 코스 생성
    
    Args:
        duration: 여행 기간 (당일치기, 1박2일, 2박3일 등)
        transport: 이동수단 (car, public, walk)
        preferences: 여행 선호사항 (예: "서울 여행", "부산 맛집 투어", "제주도 자연 여행")
        weather_info: 날씨 정보
    
    Returns:
        추천 코스 정보
    """
    import json
    
    client = get_openai_client()
    if not client:
        print("OpenAI 클라이언트 없음")
        return None
    
    try:
        # 일수 파싱
        num_days = 1
        if "1박" in duration:
            num_days = 2
        elif "2박" in duration:
            num_days = 3
        elif "3박" in duration:
            num_days = 4
        elif "4박" in duration:
            num_days = 5
        
        # 날씨 정보 텍스트
        weather_text = ""
        if weather_info and weather_info.get('forecasts'):
            weather_text = "날씨 예보:\n"
            for forecast in weather_info['forecasts'][:num_days]:
                weather_text += f"- {forecast['date']}: {forecast['weather_desc']}, {forecast['temp_min']}~{forecast['temp_max']}°C\n"
        
        # 이동수단 텍스트
        transport_text = {"car": "자동차", "public": "대중교통", "walk": "도보"}.get(transport, "자동차")
        
        # 선호사항에 따른 프롬프트
        if preferences:
            destination_prompt = f"""사용자 요청: "{preferences}"
이 요청에 맞는 여행 코스를 추천해주세요."""
        else:
            destination_prompt = """선호사항이 없으므로, 현재 한국에서 가장 트렌디하고 인기 있는 여행 코스를 추천해주세요.
SNS에서 핫한 장소, 맛집, 카페, 관광지를 포함해주세요."""
        
        response = client.chat.completions.create(
            model="gpt-4o",
            messages=[
                {
                    "role": "system",
                    "content": f"""당신은 한국 여행 전문가입니다. 
인스타그램, 유튜브, 블로그에서 인기 있는 트렌디한 여행지를 잘 알고 있습니다.

{duration} 여행 코스를 추천해주세요.
이동수단: {transport_text}
여행 일수: {num_days}일

{weather_text}

중요 규칙:
1. 실제로 존재하는 장소만 추천 (정확한 장소명 사용)
2. 각 장소의 실제 위도/경도 좌표를 정확하게 제공
3. 이동 동선을 고려해 가까운 장소끼리 묶어서 효율적으로 배치
4. SNS에서 인기 있는 포토스팟, 맛집, 카페 포함
5. 각 장소 간 예상 이동 시간 포함

JSON 형식으로 응답:
{{
    "title": "코스 제목 (예: 서울 성수동 힙플 투어)",
    "summary": "코스 요약 (트렌드 포인트 언급, 2-3문장)",
    "region": "여행 지역 (예: 서울, 부산, 제주)",
    "days": [
        {{
            "day": 1,
            "theme": "테마 (예: 성수동 카페거리 탐방)",
            "places": [
                {{
                    "order": 1,
                    "name": "정확한 장소명",
                    "lat": 위도(소수점 6자리),
                    "lng": 경도(소수점 6자리),
                    "category": "카테고리 (카페/맛집/관광지/쇼핑/자연)",
                    "duration_min": 체류시간(분),
                    "time": "09:00",
                    "activity": "추천 활동 (예: 시그니처 메뉴 주문, 포토존에서 인생샷)",
                    "tips": "꿀팁 (예: 웨이팅 피하려면 오픈런 추천)",
                    "travel_info": "다음 장소까지 이동정보 (예: 도보 5분)"
                }}
            ]
        }}
    ],
    "total_distance_km": 총 이동거리(km),
    "highlights": ["이 코스의 하이라이트 3가지"],
    "best_for": "이런 분께 추천 (예: 카페 좋아하는 2030 커플)",
    "weather_tips": "날씨/계절 관련 조언",
    "packing_list": ["준비물1", "준비물2", "준비물3"]
}}"""
                },
                {
                    "role": "user",
                    "content": destination_prompt
                }
            ],
            max_tokens=3000,
            response_format={"type": "json_object"}
        )
        
        result = json.loads(response.choices[0].message.content)
        result['optimized'] = True
        result['ai_recommended'] = True
        
        return result
    
    except Exception as e:
        print(f"여행 코스 생성 오류: {e}")
        import traceback
        traceback.print_exc()
        return None