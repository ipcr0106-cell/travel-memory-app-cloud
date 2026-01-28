"""
📍 PinMemory - 여행 추억 지도 앱
사진의 GPS 정보를 활용해 지도에 추억을 기록하는 서비스
"""

import os
import json
import streamlit as st
import streamlit.components.v1 as components
import folium
from streamlit_folium import st_folium
from datetime import datetime
from dotenv import load_dotenv

# 모듈 임포트
from auth import (
    register_user, login_user, logout_user, 
    is_logged_in, get_current_user_id, get_current_username
)
from database import (
    get_memories_by_user, create_memory, get_memory_by_id,
    update_memory, delete_memory
)
from utils import (
    extract_gps_from_image, extract_datetime_from_image,
    image_to_base64, create_thumbnail, format_datetime
)
from ai_features import (
    is_ai_available, generate_diary_from_image,
    generate_tags_from_image, improve_diary_text,
    generate_travel_summary, identify_location_from_image,
    transcribe_voice_to_text, enhance_voice_diary,
    analyze_travel_style, generate_monthly_summary,
    generate_travel_course
)
from travel_planner import (
    get_weather_forecast, get_current_weather,
    get_weather_emoji, get_weather_recommendation,
    format_duration, format_distance,
    optimize_route_nearest_neighbor, calculate_total_distance,
    estimate_travel_time, calculate_haversine_distance
)

# 환경 변수 로드
load_dotenv()

# 페이지 설정
st.set_page_config(
    page_title="PinMemory | 여행 추억 지도",
    page_icon="📍",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# ============ 스타일 정의 ============
def load_styles():
    st.markdown("""
    <style>
    /* 전체 배경 및 기본 스타일 */
    .stApp {
        background-color: #FDFCFA;
    }
    
    /* 메인 컨테이너 */
    .main .block-container {
        padding: 1rem 1.5rem;
        max-width: 100%;
    }
    
    /* 헤더 스타일 */
    .app-header {
        background: linear-gradient(135deg, #FAF6F0 0%, #F5EDE4 100%);
        padding: 1rem 1.5rem;
        border-radius: 16px;
        margin-bottom: 1rem;
        border: 1px solid #EDE6DC;
    }
    
    .app-title {
        font-family: 'Georgia', serif;
        font-size: 1.8rem;
        font-weight: 600;
        color: #5C4B3A;
        margin: 0;
    }
    
    /* 카드 스타일 */
    .memory-card {
        background: white;
        border-radius: 12px;
        padding: 1rem;
        margin-bottom: 0.75rem;
        border: 1px solid #EDE6DC;
        transition: all 0.2s ease;
    }
    
    .memory-card:hover {
        box-shadow: 0 4px 12px rgba(92, 75, 58, 0.1);
        border-color: #D4C4B0;
    }
    
    /* 썸네일 컨테이너 */
    .thumbnail-container {
        background: white;
        border-radius: 16px;
        padding: 1rem;
        border: 1px solid #EDE6DC;
    }
    
    /* 버튼 스타일 */
    .stButton > button {
        background: linear-gradient(135deg, #B8956B 0%, #9B7B5B 100%);
        color: white;
        border: none;
        border-radius: 8px;
        padding: 0.5rem 1rem;
        font-weight: 500;
        transition: all 0.2s ease;
    }
    
    .stButton > button:hover {
        background: linear-gradient(135deg, #A6845F 0%, #8B6B4B 100%);
        transform: translateY(-1px);
    }
    
    /* 로그인 폼 스타일 */
    .auth-container {
        max-width: 400px;
        margin: 4rem auto;
        padding: 2rem;
        background: white;
        border-radius: 20px;
        border: 1px solid #EDE6DC;
        box-shadow: 0 8px 32px rgba(92, 75, 58, 0.08);
    }
    
    .auth-title {
        font-family: 'Georgia', serif;
        font-size: 2rem;
        color: #5C4B3A;
        text-align: center;
        margin-bottom: 0.5rem;
    }
    
    /* 입력 필드 */
    .stTextInput > div > div > input {
        border-radius: 8px;
        border: 1px solid #EDE6DC;
        background: #FDFCFA;
    }
    
    .stTextInput > div > div > input:focus {
        border-color: #B8956B;
        box-shadow: 0 0 0 1px #B8956B;
    }
    
    /* 탭 스타일 */
    .stTabs [data-baseweb="tab-list"] {
        gap: 0.5rem;
        background: #FAF6F0;
        padding: 0.5rem;
        border-radius: 12px;
    }
    
    .stTabs [data-baseweb="tab"] {
        border-radius: 8px;
        color: #8B7355;
        padding: 0.5rem 1rem;
    }
    
    .stTabs [aria-selected="true"] {
        background: white;
        color: #5C4B3A;
    }
    
    /* 지도 컨테이너 */
    .map-wrapper {
        border-radius: 16px;
        overflow: hidden;
        border: 1px solid #EDE6DC;
    }
    
    /* 패널 스타일 */
    .panel-header {
        background: white;
        border-radius: 12px;
        padding: 0.75rem 1rem;
        border: 1px solid #EDE6DC;
        margin-bottom: 0.75rem;
    }
    
    .panel-title {
        color: #5C4B3A;
        font-size: 1rem;
        font-weight: 600;
        margin: 0;
    }
    
    /* 스타일 분석 카드 */
    .style-card {
        background: linear-gradient(135deg, #FAF6F0 0%, #F5EDE4 100%);
        border-radius: 16px;
        padding: 1.5rem;
        border: 1px solid #EDE6DC;
        text-align: center;
    }
    
    .style-emoji {
        font-size: 3rem;
        margin-bottom: 0.5rem;
    }
    
    .style-type {
        font-size: 1.3rem;
        font-weight: 600;
        color: #5C4B3A;
        margin-bottom: 1rem;
    }
    
    .style-keywords {
        display: flex;
        flex-wrap: wrap;
        gap: 0.5rem;
        justify-content: center;
        margin-bottom: 1rem;
    }
    
    .style-keyword {
        background: white;
        color: #B8956B;
        padding: 0.3rem 0.8rem;
        border-radius: 20px;
        font-size: 0.85rem;
        border: 1px solid #EDE6DC;
    }
    
    /* 스크롤바 커스텀 */
    ::-webkit-scrollbar {
        width: 6px;
    }
    
    ::-webkit-scrollbar-track {
        background: #FAF6F0;
        border-radius: 3px;
    }
    
    ::-webkit-scrollbar-thumb {
        background: #D4C4B0;
        border-radius: 3px;
    }
    
    ::-webkit-scrollbar-thumb:hover {
        background: #B8956B;
    }
    
    /* 빈 상태 */
    .empty-state {
        text-align: center;
        padding: 3rem 1rem;
        color: #8B7355;
    }
    
    .empty-icon {
        font-size: 3rem;
        margin-bottom: 1rem;
    }
    
    /* 요약 박스 */
    .summary-box {
        background: #FAF6F0;
        border-radius: 12px;
        padding: 1.25rem;
        border: 1px solid #EDE6DC;
        line-height: 1.7;
        color: #5C4B3A;
    }
    
    /* iframe 지도 스타일 */
    iframe {
        border-radius: 12px;
    }
    </style>
    """, unsafe_allow_html=True)


# ============ 지도 컴포넌트 (Folium) ============
def create_map(memories: list, selected_id: int = None):
    """Folium 지도 생성"""
    # 중심점 계산
    if memories:
        center_lat = sum(m['latitude'] for m in memories) / len(memories)
        center_lng = sum(m['longitude'] for m in memories) / len(memories)
        zoom = 11
    else:
        center_lat = 37.5665
        center_lng = 126.9780
        zoom = 11
    
    # 선택된 메모리가 있으면 그 위치로 중심 이동
    if selected_id:
        for m in memories:
            if m['id'] == selected_id:
                center_lat = m['latitude']
                center_lng = m['longitude']
                zoom = 14
                break
    
    # 지도 생성 (베이지/크림 톤에 맞는 스타일)
    m = folium.Map(
        location=[center_lat, center_lng],
        zoom_start=zoom,
        tiles='cartodbpositron'  # 밝고 심플한 스타일
    )
    
    # 마커 추가
    for memory in memories:
        is_selected = memory['id'] == selected_id
        
        # 커스텀 아이콘
        if is_selected:
            icon = folium.DivIcon(
                html=f'''
                <div style="
                    background: linear-gradient(135deg, #5C4B3A 0%, #3D3027 100%);
                    width: 36px; height: 36px;
                    border-radius: 50% 50% 50% 0;
                    transform: rotate(-45deg);
                    display: flex; align-items: center; justify-content: center;
                    box-shadow: 0 4px 12px rgba(0,0,0,0.3);
                    border: 3px solid white;
                ">
                    <span style="transform: rotate(45deg); font-size: 14px;">📍</span>
                </div>
                ''',
                icon_size=(36, 36),
                icon_anchor=(18, 36)
            )
        else:
            icon = folium.DivIcon(
                html=f'''
                <div style="
                    background: linear-gradient(135deg, #B8956B 0%, #9B7B5B 100%);
                    width: 30px; height: 30px;
                    border-radius: 50% 50% 50% 0;
                    transform: rotate(-45deg);
                    display: flex; align-items: center; justify-content: center;
                    box-shadow: 0 3px 8px rgba(0,0,0,0.2);
                    border: 2px solid white;
                    cursor: pointer;
                ">
                    <span style="transform: rotate(45deg); font-size: 12px;">📍</span>
                </div>
                ''',
                icon_size=(30, 30),
                icon_anchor=(15, 30)
            )
        
        # 팝업 내용
        title = memory.get('title', '추억')[:20]
        location = memory.get('location_name', '')[:30]
        popup_html = f'''
        <div style="font-family: -apple-system, sans-serif; min-width: 120px;">
            <b style="color: #5C4B3A;">{title}</b><br>
            <span style="color: #8B7355; font-size: 12px;">📍 {location}</span>
        </div>
        '''
        
        folium.Marker(
            location=[memory['latitude'], memory['longitude']],
            icon=icon,
            popup=folium.Popup(popup_html, max_width=200),
            tooltip=title
        ).add_to(m)
    
    return m


# ============ 인증 화면 ============
def render_auth_page():
    """로그인/회원가입 페이지"""
    st.markdown("""
    <div style="text-align: center; margin-top: 3rem; margin-bottom: 2rem;">
        <div style="font-size: 4rem; margin-bottom: 1rem;">📍</div>
        <h1 style="font-family: Georgia, serif; color: #5C4B3A; font-size: 2.5rem; margin-bottom: 0.5rem;">
            PinMemory
        </h1>
        <p style="color: #8B7355; font-size: 1.1rem;">
            사진 속 순간들을 지도 위에 기록하세요
        </p>
    </div>
    """, unsafe_allow_html=True)
    
    col1, col2, col3 = st.columns([1, 1.2, 1])
    
    with col2:
        tab1, tab2 = st.tabs(["🔑 로그인", "✨ 회원가입"])
        
        with tab1:
            with st.form("login_form"):
                username = st.text_input("아이디", placeholder="아이디를 입력하세요")
                password = st.text_input("비밀번호", type="password", placeholder="비밀번호를 입력하세요")
                
                submitted = st.form_submit_button("로그인", use_container_width=True)
                
                if submitted:
                    if username and password:
                        success, message = login_user(username, password)
                        if success:
                            st.success(message)
                            st.rerun()
                        else:
                            st.error(message)
                    else:
                        st.warning("아이디와 비밀번호를 입력해주세요.")
        
        with tab2:
            with st.form("register_form"):
                new_username = st.text_input("아이디", placeholder="3자 이상", key="reg_user")
                new_password = st.text_input("비밀번호", type="password", placeholder="4자 이상", key="reg_pass")
                confirm_password = st.text_input("비밀번호 확인", type="password", placeholder="비밀번호 재입력", key="reg_confirm")
                
                submitted = st.form_submit_button("회원가입", use_container_width=True)
                
                if submitted:
                    if not all([new_username, new_password, confirm_password]):
                        st.warning("모든 항목을 입력해주세요.")
                    elif new_password != confirm_password:
                        st.error("비밀번호가 일치하지 않습니다.")
                    else:
                        success, message = register_user(new_username, new_password)
                        if success:
                            st.success(message)
                        else:
                            st.error(message)


# ============ 메인 앱 화면 ============
def render_main_app():
    """메인 앱 렌더링"""
    user_id = get_current_user_id()
    username = get_current_username()
    
    # 세션 상태 초기화
    if 'selected_memory' not in st.session_state:
        st.session_state.selected_memory = None
    if 'current_view' not in st.session_state:
        st.session_state.current_view = 'list'  # list, upload, detail, summary, style
    
    # 사용자의 메모리 가져오기
    memories = get_memories_by_user(user_id)
    
    # 헤더 - 앱 타이틀
    st.markdown(f"""
    <div style="display: flex; align-items: center; gap: 0.5rem; margin-bottom: 0.5rem;">
        <span style="font-size: 1.8rem;">📍</span>
        <span style="font-family: Georgia, serif; font-size: 1.5rem; font-weight: 600; color: #5C4B3A;">
            PinMemory
        </span>
        <span style="color: #8B7355; font-size: 0.9rem; margin-left: 1rem;">
            {username}님의 여행 지도
        </span>
    </div>
    """, unsafe_allow_html=True)
    
    # 두 번째 줄: 기능 버튼들
    btn_cols = st.columns([1, 1, 1, 1, 1])
    
    with btn_cols[0]:
        if st.button("➕ 추억 추가", use_container_width=True):
            st.session_state.current_view = 'upload'
            st.session_state.selected_memory = None
    
    with btn_cols[1]:
        if st.button("📖 여행 요약", use_container_width=True):
            st.session_state.current_view = 'summary'
    
    with btn_cols[2]:
        if st.button("🧭 내 스타일", use_container_width=True):
            st.session_state.current_view = 'style'
    
    with btn_cols[3]:
        if st.button("🗺️ 코스 추천", use_container_width=True):
            st.session_state.current_view = 'course'
    
    with btn_cols[4]:
        if st.button("🚪 로그아웃", use_container_width=True):
            logout_user()
            st.rerun()
    
    # API 키 설정
    with st.expander("🔑 API 설정", expanded=False):
        api_tab1, api_tab2, api_tab3 = st.tabs(["OpenAI", "카카오맵", "OpenWeather"])
        
        # OpenAI API
        with api_tab1:
            st.caption("AI 기능 (일기 생성, 음성 변환, 코스 추천 등)")
            current_openai = st.session_state.get('openai_api_key', '')
            if current_openai:
                st.success("✅ 설정됨")
            else:
                st.warning("⚠️ 미설정")
            
            new_openai = st.text_input(
                "OpenAI API Key",
                type="password",
                placeholder="sk-...",
                help="https://platform.openai.com/api-keys",
                key="openai_input"
            )
            if st.button("저장", key="save_openai", use_container_width=True):
                if new_openai:
                    st.session_state['openai_api_key'] = new_openai
                    st.rerun()
        
        # 카카오맵 API
        with api_tab2:
            st.caption("코스 추천 지도 (JavaScript 키)")
            current_kakao = st.session_state.get('kakao_js_key', '')
            if current_kakao:
                st.success("✅ 설정됨")
            else:
                st.warning("⚠️ 미설정")
            
            new_kakao = st.text_input(
                "카카오 JavaScript Key",
                type="password",
                placeholder="JavaScript 키",
                help="developers.kakao.com에서 발급",
                key="kakao_input"
            )
            if st.button("저장", key="save_kakao", use_container_width=True):
                if new_kakao:
                    st.session_state['kakao_js_key'] = new_kakao
                    st.rerun()
            
            st.caption("💡 플랫폼 > Web에서 도메인 등록 필요")
            st.caption("➡️ https://*.streamlit.app")
        
        # OpenWeather API
        with api_tab3:
            st.caption("날씨 정보 (코스 추천 시 활용)")
            current_weather = st.session_state.get('openweather_api_key', '')
            if current_weather:
                st.success("✅ 설정됨")
            else:
                st.warning("⚠️ 미설정 (선택사항)")
            
            new_weather = st.text_input(
                "OpenWeather API Key",
                type="password",
                placeholder="API Key",
                help="https://openweathermap.org/api (무료)",
                key="weather_input"
            )
            if st.button("저장", key="save_weather", use_container_width=True):
                if new_weather:
                    st.session_state['openweather_api_key'] = new_weather
                    st.rerun()
        
        st.caption("💡 API 키는 브라우저 세션에만 저장됩니다.")
    
    st.markdown("<div style='height: 0.5rem;'></div>", unsafe_allow_html=True)
    
    # 코스 추천 뷰는 별도 레이아웃
    if st.session_state.current_view == 'course':
        render_course_panel(memories)
        return
    
    # 메인 레이아웃 (지도 2/3 + 사이드패널 1/3)
    map_col, side_col = st.columns([2, 1])
    
    with map_col:
        # 지도 렌더링
        st.markdown('<div class="map-wrapper">', unsafe_allow_html=True)
        travel_map = create_map(memories, st.session_state.selected_memory)
        map_data = st_folium(
            travel_map,
            width=None,
            height=550,
            returned_objects=["last_object_clicked"],
            key="main_map"
        )
        st.markdown('</div>', unsafe_allow_html=True)
        
        # 마커 클릭 감지
        if map_data and map_data.get("last_object_clicked"):
            clicked = map_data["last_object_clicked"]
            clicked_lat = clicked.get("lat")
            clicked_lng = clicked.get("lng")
            
            # 클릭된 위치와 가장 가까운 메모리 찾기
            for m in memories:
                if abs(m['latitude'] - clicked_lat) < 0.0001 and abs(m['longitude'] - clicked_lng) < 0.0001:
                    if st.session_state.selected_memory != m['id']:
                        st.session_state.selected_memory = m['id']
                        st.session_state.current_view = 'detail'
                        st.rerun()
                    break
    
    with side_col:
        # 뷰에 따라 패널 렌더링
        if st.session_state.current_view == 'upload':
            render_upload_panel(user_id)
        elif st.session_state.current_view == 'detail' and st.session_state.selected_memory:
            render_detail_panel(user_id, memories)
        elif st.session_state.current_view == 'summary':
            render_summary_panel(memories)
        elif st.session_state.current_view == 'style':
            render_style_panel(memories)
        else:
            render_thumbnail_panel(memories)


def render_thumbnail_panel(memories: list):
    """썸네일 목록 패널"""
    st.markdown("""
    <div class="panel-header">
        <p class="panel-title">📸 나의 추억들</p>
    </div>
    """, unsafe_allow_html=True)
    
    if not memories:
        st.markdown("""
        <div class="empty-state">
            <div class="empty-icon">🗺️</div>
            <p>아직 기록된 추억이 없어요</p>
            <p style="font-size: 0.85rem; margin-top: 0.5rem;">
                상단의 '추억 추가' 버튼을 눌러<br>첫 번째 추억을 기록해보세요!
            </p>
        </div>
        """, unsafe_allow_html=True)
        return
    
    # 썸네일 그리드
    container = st.container(height=480)
    with container:
        cols = st.columns(2)
        for idx, memory in enumerate(memories):
            with cols[idx % 2]:
                # 날짜 추출
                taken_at = memory.get('taken_at') or memory.get('created_at')
                if isinstance(taken_at, str):
                    try:
                        taken_at = datetime.fromisoformat(taken_at)
                    except:
                        taken_at = None
                
                date_str = taken_at.strftime('%y.%m.%d') if taken_at else ''
                
                # 썸네일 이미지
                if memory.get('image_data'):
                    st.markdown(f"""
                    <div style="position: relative; aspect-ratio: 1; border-radius: 8px; overflow: hidden; 
                                margin-bottom: 0.4rem; border: 1px solid #EDE6DC;">
                        <img src="data:image/jpeg;base64,{memory['image_data']}" 
                             style="width: 100%; height: 100%; object-fit: cover;">
                        <div style="position: absolute; bottom: 0; left: 0; right: 0; 
                                    background: linear-gradient(transparent, rgba(0,0,0,0.6));
                                    color: white; padding: 0.4rem; font-size: 0.7rem;">
                            {date_str}
                        </div>
                    </div>
                    """, unsafe_allow_html=True)
                
                # 클릭 버튼
                btn_label = memory.get('title', '')[:12] or memory.get('location_name', '')[:12] or '📍 보기'
                if st.button(btn_label, key=f"mem_{memory['id']}", use_container_width=True):
                    st.session_state.selected_memory = memory['id']
                    st.session_state.current_view = 'detail'
                    st.rerun()


def render_upload_panel(user_id: int):
    """업로드 패널"""
    st.markdown("""
    <div class="panel-header">
        <p class="panel-title">✨ 새로운 추억 기록하기</p>
    </div>
    """, unsafe_allow_html=True)
    
    if st.button("← 목록으로", key="back_from_upload"):
        st.session_state.current_view = 'list'
        st.rerun()
    
    # 입력 방식 선택
    input_method = st.radio(
        "입력 방식",
        ["📷 사진 업로드", "🎤 음성 일기"],
        horizontal=True,
        label_visibility="collapsed"
    )
    
    if input_method == "📷 사진 업로드":
        render_photo_upload(user_id)
    else:
        render_voice_diary(user_id)


def render_photo_upload(user_id: int):
    """사진 업로드 처리"""
    uploaded_file = st.file_uploader(
        "사진을 업로드하세요",
        type=['jpg', 'jpeg', 'png'],
        help="GPS 정보가 포함된 사진을 권장합니다"
    )
    
    if uploaded_file:
        image_bytes = uploaded_file.read()
        
        # GPS 정보 추출
        gps = extract_gps_from_image(image_bytes)
        taken_at = extract_datetime_from_image(image_bytes)
        
        # 이미지 Base64 변환
        image_b64 = image_to_base64(image_bytes)
        
        # 미리보기
        st.image(f"data:image/jpeg;base64,{image_b64}", use_container_width=True)
        
        if gps:
            st.success(f"📍 GPS 발견: {gps[0]:.4f}, {gps[1]:.4f}")
            latitude, longitude = gps
        else:
            st.warning("⚠️ GPS 정보가 없습니다. 수동 입력해주세요.")
            col1, col2 = st.columns(2)
            with col1:
                latitude = st.number_input("위도", value=37.5665, format="%.6f")
            with col2:
                longitude = st.number_input("경도", value=126.9780, format="%.6f")
        
        if taken_at:
            st.info(f"📅 촬영일: {format_datetime(taken_at)}")
        
        st.markdown("---")
        
        # 제목 & 장소
        title = st.text_input("제목", placeholder="이 순간을 한 마디로...")
        location_name = st.text_input("장소명", placeholder="예: 제주도 협재해수욕장")
        
        # AI 기능
        if is_ai_available():
            st.markdown("##### 🤖 AI 도우미")
            ai_col1, ai_col2 = st.columns(2)
            
            with ai_col1:
                if st.button("🪄 장소 추측", use_container_width=True):
                    with st.spinner("분석 중..."):
                        guess = identify_location_from_image(image_b64)
                        if guess:
                            st.session_state['ai_location'] = guess
                            st.rerun()
            
            with ai_col2:
                if st.button("✍️ 일기 생성", use_container_width=True):
                    with st.spinner("일기 작성 중..."):
                        diary = generate_diary_from_image(image_b64, location_name)
                        if diary:
                            st.session_state['ai_diary'] = diary
                            st.rerun()
            
            # AI 결과 표시
            if 'ai_location' in st.session_state:
                st.info(f"📍 추측 장소: {st.session_state['ai_location']}")
            
            if 'ai_diary' in st.session_state:
                st.info(f"✍️ AI 초안: {st.session_state['ai_diary'][:100]}...")
        
        # 일기 내용
        default_content = st.session_state.get('ai_diary', '')
        content = st.text_area(
            "일기",
            value=default_content,
            placeholder="이 순간의 감정, 생각, 이야기를 적어보세요...",
            height=120
        )
        
        # 저장
        if st.button("💾 추억 저장하기", use_container_width=True, type="primary"):
            memory_id = create_memory(
                user_id=user_id,
                latitude=latitude,
                longitude=longitude,
                title=title,
                content=content,
                location_name=location_name or st.session_state.get('ai_location', ''),
                image_data=image_b64,
                taken_at=taken_at
            )
            
            # 세션 정리
            for key in ['ai_location', 'ai_diary']:
                if key in st.session_state:
                    del st.session_state[key]
            
            st.success("✨ 추억이 저장되었습니다!")
            st.session_state.current_view = 'list'
            st.session_state.selected_memory = memory_id
            st.rerun()


def render_voice_diary(user_id: int):
    """음성 일기 녹음/업로드"""
    st.markdown("""
    <div style="background: #FAF6F0; padding: 1rem; border-radius: 12px; margin-bottom: 1rem;">
        <p style="color: #5C4B3A; margin: 0; font-size: 0.9rem;">
            🎤 음성으로 여행 일기를 기록하세요.<br>
            녹음 파일을 업로드하면 AI가 텍스트로 변환해드립니다.
        </p>
    </div>
    """, unsafe_allow_html=True)
    
    # 음성 파일 업로드
    audio_file = st.file_uploader(
        "음성 파일 업로드",
        type=['mp3', 'wav', 'm4a', 'ogg', 'webm'],
        help="녹음된 음성 파일을 업로드하세요"
    )
    
    if audio_file:
        st.audio(audio_file)
        
        # 음성 → 텍스트 변환
        if st.button("🎤 텍스트로 변환", use_container_width=True):
            if is_ai_available():
                with st.spinner("음성을 분석하고 있습니다..."):
                    audio_bytes = audio_file.read()
                    file_ext = audio_file.name.split('.')[-1]
                    transcript = transcribe_voice_to_text(audio_bytes, file_ext)
                    
                    if transcript:
                        st.session_state['voice_transcript'] = transcript
                        st.rerun()
                    else:
                        st.error("음성 변환에 실패했습니다.")
            else:
                st.warning("OpenAI API 키가 필요합니다.")
    
    # 변환된 텍스트 표시
    if 'voice_transcript' in st.session_state:
        st.markdown("##### 📝 변환된 텍스트")
        transcript = st.text_area(
            "변환 결과 (수정 가능)",
            value=st.session_state['voice_transcript'],
            height=100,
            label_visibility="collapsed"
        )
        
        # 다듬기 버튼
        if st.button("✨ 일기 형식으로 다듬기", use_container_width=True):
            with st.spinner("다듬는 중..."):
                enhanced = enhance_voice_diary(transcript)
                if enhanced:
                    st.session_state['voice_enhanced'] = enhanced
                    st.rerun()
    
    # 다듬어진 일기
    if 'voice_enhanced' in st.session_state:
        st.markdown("##### ✍️ 다듬어진 일기")
        content = st.text_area(
            "최종 일기",
            value=st.session_state['voice_enhanced'],
            height=120,
            label_visibility="collapsed"
        )
        
        st.markdown("---")
        
        # 위치 정보 입력
        title = st.text_input("제목", placeholder="이 순간을 한 마디로...")
        location_name = st.text_input("장소명", placeholder="예: 제주도 협재해수욕장")
        
        col1, col2 = st.columns(2)
        with col1:
            latitude = st.number_input("위도", value=37.5665, format="%.6f")
        with col2:
            longitude = st.number_input("경도", value=126.9780, format="%.6f")
        
        # 저장
        if st.button("💾 음성 일기 저장", use_container_width=True, type="primary"):
            memory_id = create_memory(
                user_id=user_id,
                latitude=latitude,
                longitude=longitude,
                title=title,
                content=content,
                location_name=location_name
            )
            
            # 세션 정리
            for key in ['voice_transcript', 'voice_enhanced']:
                if key in st.session_state:
                    del st.session_state[key]
            
            st.success("✨ 음성 일기가 저장되었습니다!")
            st.session_state.current_view = 'list'
            st.rerun()


def render_detail_panel(user_id: int, memories: list):
    """상세보기 패널"""
    memory = get_memory_by_id(st.session_state.selected_memory, user_id)
    
    if not memory:
        st.error("추억을 찾을 수 없습니다.")
        st.session_state.current_view = 'list'
        return
    
    if st.button("← 목록으로", key="back_from_detail"):
        st.session_state.current_view = 'list'
        st.session_state.selected_memory = None
        st.rerun()
    
    # 스크롤 컨테이너
    container = st.container(height=500)
    with container:
        # 이미지
        if memory.get('image_data'):
            st.image(
                f"data:image/jpeg;base64,{memory['image_data']}",
                use_container_width=True
            )
        
        # 제목 & 장소
        st.markdown(f"""
        <h2 style="color: #5C4B3A; font-size: 1.3rem; margin: 1rem 0 0.5rem;">
            {memory.get('title', '추억')}
        </h2>
        <p style="color: #B8956B; font-size: 0.9rem; margin-bottom: 0.5rem;">
            📍 {memory.get('location_name', '위치 정보 없음')}
        </p>
        """, unsafe_allow_html=True)
        
        # 날짜
        taken_at = memory.get('taken_at') or memory.get('created_at')
        if taken_at:
            if isinstance(taken_at, str):
                try:
                    taken_at = datetime.fromisoformat(taken_at)
                except:
                    taken_at = None
            if taken_at:
                st.markdown(f"""
                <p style="color: #8B7355; font-size: 0.85rem; margin-bottom: 1rem;">
                    📅 {taken_at.strftime('%Y년 %m월 %d일')}
                </p>
                """, unsafe_allow_html=True)
        
        # 일기 내용
        if memory.get('content'):
            st.markdown(f"""
            <div class="summary-box">
                {memory['content']}
            </div>
            """, unsafe_allow_html=True)
        
        # 태그
        if memory.get('tags'):
            tags_html = ' '.join([
                f'<span class="style-keyword">#{tag}</span>'
                for tag in memory['tags']
            ])
            st.markdown(f'<div style="margin-top: 1rem;">{tags_html}</div>', unsafe_allow_html=True)
    
    # 액션 버튼
    st.markdown("<div style='height: 0.5rem;'></div>", unsafe_allow_html=True)
    col1, col2 = st.columns(2)
    
    with col2:
        if st.button("🗑️ 삭제", use_container_width=True):
            if delete_memory(memory['id'], user_id):
                st.success("삭제되었습니다.")
                st.session_state.current_view = 'list'
                st.session_state.selected_memory = None
                st.rerun()


def render_summary_panel(memories: list):
    """여행 요약 패널"""
    st.markdown("""
    <div class="panel-header">
        <p class="panel-title">📖 여행 요약</p>
    </div>
    """, unsafe_allow_html=True)
    
    if st.button("← 목록으로", key="back_from_summary"):
        st.session_state.current_view = 'list'
        st.rerun()
    
    if not memories:
        st.markdown("""
        <div class="empty-state">
            <div class="empty-icon">📝</div>
            <p>요약할 여행 기록이 없어요</p>
        </div>
        """, unsafe_allow_html=True)
        return
    
    if not is_ai_available():
        st.warning("OpenAI API 키가 필요합니다.")
        return
    
    st.markdown(f"""
    <div style="background: #FAF6F0; padding: 1rem; border-radius: 12px; margin-bottom: 1rem;">
        <p style="color: #5C4B3A; margin: 0;">
            📊 총 <b>{len(memories)}개</b>의 추억이 기록되어 있어요
        </p>
    </div>
    """, unsafe_allow_html=True)
    
    # 전체 요약
    if st.button("✨ 전체 여행 요약 생성", use_container_width=True, type="primary"):
        with st.spinner("여행을 돌아보고 있습니다..."):
            summary = generate_travel_summary(memories)
            if summary:
                st.session_state['travel_summary'] = summary
                st.rerun()
    
    if 'travel_summary' in st.session_state:
        st.markdown("##### 📖 나의 여행 이야기")
        st.markdown(f"""
        <div class="summary-box">
            {st.session_state['travel_summary']}
        </div>
        """, unsafe_allow_html=True)
    
    st.markdown("---")
    
    # 월별 요약
    st.markdown("##### 📅 월별 요약")
    
    # 기록이 있는 월 추출
    months = set()
    for m in memories:
        taken_at = m.get('taken_at') or m.get('created_at')
        if taken_at:
            if isinstance(taken_at, str):
                try:
                    taken_at = datetime.fromisoformat(taken_at)
                except:
                    continue
            months.add((taken_at.year, taken_at.month))
    
    months = sorted(months, reverse=True)[:6]  # 최근 6개월
    
    if months:
        selected_month = st.selectbox(
            "월 선택",
            options=months,
            format_func=lambda x: f"{x[0]}년 {x[1]}월"
        )
        
        if st.button("📅 월별 요약 생성", use_container_width=True):
            with st.spinner("해당 월을 돌아보고 있습니다..."):
                monthly = generate_monthly_summary(memories, selected_month[0], selected_month[1])
                if monthly:
                    st.session_state['monthly_summary'] = monthly
                    st.rerun()
        
        if 'monthly_summary' in st.session_state:
            st.markdown(f"""
            <div class="summary-box">
                {st.session_state['monthly_summary']}
            </div>
            """, unsafe_allow_html=True)


def render_style_panel(memories: list):
    """여행 스타일 분석 패널"""
    st.markdown("""
    <div class="panel-header">
        <p class="panel-title">🧭 나의 여행 스타일</p>
    </div>
    """, unsafe_allow_html=True)
    
    if st.button("← 목록으로", key="back_from_style"):
        st.session_state.current_view = 'list'
        st.rerun()
    
    if len(memories) < 3:
        st.markdown("""
        <div class="empty-state">
            <div class="empty-icon">🧭</div>
            <p>스타일 분석을 위해 최소 3개의<br>여행 기록이 필요해요</p>
        </div>
        """, unsafe_allow_html=True)
        return
    
    if not is_ai_available():
        st.warning("OpenAI API 키가 필요합니다.")
        return
    
    # 분석 버튼
    if st.button("🔍 내 여행 스타일 분석하기", use_container_width=True, type="primary"):
        with st.spinner("당신의 여행 기록을 분석하고 있습니다..."):
            style = analyze_travel_style(memories)
            if style:
                st.session_state['travel_style'] = style
                st.rerun()
    
    # 분석 결과 표시
    if 'travel_style' in st.session_state:
        style = st.session_state['travel_style']
        
        # 메인 스타일 카드
        st.markdown(f"""
        <div class="style-card">
            <div class="style-emoji">{style.get('travel_type_emoji', '🧭')}</div>
            <div class="style-type">{style.get('travel_type', '여행가')}</div>
            <div class="style-keywords">
                {''.join([f'<span class="style-keyword">{kw}</span>' for kw in style.get('keywords', [])])}
            </div>
        </div>
        """, unsafe_allow_html=True)
        
        st.markdown("<div style='height: 1rem;'></div>", unsafe_allow_html=True)
        
        # 상세 분석
        if style.get('preferred_places'):
            st.markdown(f"""
            <div class="summary-box" style="margin-bottom: 0.75rem;">
                <b>🏖️ 선호 장소</b><br>
                {style.get('preferred_places')}
            </div>
            """, unsafe_allow_html=True)
        
        if style.get('travel_pattern'):
            st.markdown(f"""
            <div class="summary-box" style="margin-bottom: 0.75rem;">
                <b>📊 여행 패턴</b><br>
                {style.get('travel_pattern')}
            </div>
            """, unsafe_allow_html=True)
        
        if style.get('recommendation'):
            st.markdown(f"""
            <div class="summary-box" style="margin-bottom: 0.75rem;">
                <b>✨ 추천</b><br>
                {style.get('recommendation')}
            </div>
            """, unsafe_allow_html=True)
        
        if style.get('fun_fact'):
            st.markdown(f"""
            <div style="background: linear-gradient(135deg, #B8956B22 0%, #9B7B5B22 100%);
                        padding: 1rem; border-radius: 12px; border: 1px solid #D4C4B0;">
                <p style="color: #5C4B3A; margin: 0; font-size: 0.9rem;">
                    💡 {style.get('fun_fact')}
                </p>
            </div>
            """, unsafe_allow_html=True)


def render_course_panel(memories: list):
    """AI 여행 코스 추천 패널 (전체 화면)"""
    
    # 뒤로가기 버튼
    if st.button("← 지도로 돌아가기", key="back_from_course"):
        st.session_state.current_view = 'list'
        # 코스 관련 세션 정리
        for key in ['generated_course', 'course_weather']:
            if key in st.session_state:
                del st.session_state[key]
        st.rerun()
    
    st.markdown("""
    <div class="panel-header" style="margin-bottom: 1rem;">
        <p class="panel-title">🗺️ AI 여행 코스 추천</p>
    </div>
    """, unsafe_allow_html=True)
    
    st.markdown("""
    <p style="color: #8B7355; font-size: 0.9rem; margin-bottom: 1rem;">
        🔥 AI가 SNS, 블로그에서 인기 있는 <b>트렌디한 여행지</b>를 찾아 최적의 코스를 만들어드려요!
    </p>
    """, unsafe_allow_html=True)
    
    # API 키 체크
    has_openai = bool(st.session_state.get('openai_api_key', ''))
    has_weather = bool(st.session_state.get('openweather_api_key', ''))
    
    if not has_openai:
        st.warning("⚠️ 코스 추천을 위해 OpenAI API 키가 필요합니다. 상단의 'API 설정'에서 입력해주세요.")
        return
    
    # 여행지/선호사항 입력 (메인)
    st.markdown("### 🎯 어디로 여행가시나요?")
    
    preferences = st.text_input(
        "여행지 또는 선호사항",
        placeholder="예: 서울 성수동 카페투어, 부산 해운대 맛집, 제주도 동쪽 자연여행...",
        help="구체적으로 입력할수록 더 좋은 코스를 추천해드려요!"
    )
    
    # 예시 버튼
    st.markdown("**💡 인기 추천:**")
    example_cols = st.columns(4)
    examples = [
        "서울 성수동 힙플 투어",
        "부산 해운대 맛집여행", 
        "제주 동쪽 자연 힐링",
        "강릉 카페거리 당일치기"
    ]
    
    for i, example in enumerate(examples):
        with example_cols[i]:
            if st.button(example, key=f"example_{i}", use_container_width=True):
                st.session_state['course_preference'] = example
                st.rerun()
    
    # 세션에 저장된 예시가 있으면 사용
    if 'course_preference' in st.session_state and not preferences:
        preferences = st.session_state['course_preference']
        st.info(f"선택된 여행: **{preferences}**")
    
    st.markdown("---")
    
    # 설정 영역
    st.markdown("### ⚙️ 여행 설정")
    
    setting_cols = st.columns([1, 1, 1])
    
    with setting_cols[0]:
        duration_options = {
            "당일치기": "당일치기",
            "1박 2일": "1박2일",
            "2박 3일": "2박3일",
            "3박 4일": "3박4일",
            "4박 5일": "4박5일"
        }
        duration = st.selectbox(
            "여행 기간",
            options=list(duration_options.keys()),
            index=1
        )
    
    with setting_cols[1]:
        transport_options = {
            "🚗 자동차": "car",
            "🚌 대중교통": "public",
            "🚶 도보": "walk"
        }
        transport = st.selectbox(
            "이동 수단",
            options=list(transport_options.keys())
        )
    
    with setting_cols[2]:
        # 날씨 정보 (서울 기본)
        if has_weather:
            if 'course_weather' not in st.session_state:
                weather_data = get_weather_forecast(37.5665, 126.9780)  # 서울 기준
                st.session_state['course_weather'] = weather_data
            
            weather_data = st.session_state.get('course_weather')
            if weather_data and weather_data.get('forecasts'):
                forecast = weather_data['forecasts'][0]
                emoji = get_weather_emoji(forecast['weather_main'])
                st.metric(
                    "서울 날씨",
                    f"{emoji} {forecast['temp_min']}~{forecast['temp_max']}°C",
                    f"강수 {forecast['rain_prob']}%"
                )
        else:
            st.caption("🌤️ 날씨 API 미설정")
    
    st.markdown("")
    
    # 코스 생성 버튼
    if st.button("✨ AI 코스 생성하기", use_container_width=True, type="primary"):
        if not preferences:
            # 선호사항 없으면 트렌디한 코스 추천
            preferences = ""
        
        with st.spinner("🔍 트렌디한 여행지를 찾고 있습니다..."):
            try:
                weather_info = st.session_state.get('course_weather')
                course = generate_travel_course(
                    duration=duration_options[duration],
                    transport=transport_options[transport],
                    preferences=preferences,
                    weather_info=weather_info
                )
                if course:
                    st.session_state['generated_course'] = course
                    # 예시 선택 초기화
                    if 'course_preference' in st.session_state:
                        del st.session_state['course_preference']
                    st.rerun()
                else:
                    st.error("코스 생성에 실패했습니다. 다시 시도해주세요.")
            except Exception as e:
                st.error(f"오류 발생: {str(e)}")
    
    st.markdown("---")
    
    # 생성된 코스 표시
    if 'generated_course' in st.session_state:
        course = st.session_state['generated_course']
        
        # 총 이동거리
        total_distance = course.get('total_distance_km', 0)
        region = course.get('region', '')
        
        # 코스 제목
        st.markdown(f"""
        <div style="background: linear-gradient(135deg, #FAF6F0 0%, #F5EDE4 100%);
                    padding: 1.5rem; border-radius: 16px; border: 1px solid #EDE6DC; margin-bottom: 1rem;">
            <div style="display: flex; justify-content: space-between; align-items: flex-start;">
                <div>
                    <div style="display: flex; align-items: center; gap: 0.5rem; margin-bottom: 0.3rem;">
                        <span style="background: #B8956B; color: white; padding: 0.2rem 0.6rem; 
                                     border-radius: 12px; font-size: 0.75rem; font-weight: 600;">
                            🔥 AI 추천
                        </span>
                        {f'<span style="color: #8B7355; font-size: 0.85rem;">📍 {region}</span>' if region else ''}
                    </div>
                    <h2 style="color: #5C4B3A; margin: 0 0 0.5rem 0; font-size: 1.5rem;">
                        {course.get('title', '추천 여행 코스')}
                    </h2>
                    <p style="color: #8B7355; margin: 0; font-size: 0.95rem;">
                        {course.get('summary', '')}
                    </p>
                </div>
                <div style="text-align: right; min-width: 100px;">
                    <p style="color: #B8956B; font-size: 0.8rem; margin: 0;">총 이동거리</p>
                    <p style="color: #5C4B3A; font-size: 1.3rem; font-weight: 600; margin: 0;">
                        {total_distance if total_distance else '?'}km
                    </p>
                </div>
            </div>
        </div>
        """, unsafe_allow_html=True)
        
        # 하이라이트 & 추천 대상
        info_cols = st.columns(2)
        with info_cols[0]:
            highlights = course.get('highlights', [])
            if highlights:
                st.markdown("**✨ 코스 하이라이트**")
                for h in highlights[:3]:
                    st.markdown(f"- {h}")
        
        with info_cols[1]:
            best_for = course.get('best_for', '')
            if best_for:
                st.markdown("**👥 이런 분께 추천**")
                st.markdown(f"_{best_for}_")
        
        # 날씨 팁
        if course.get('weather_tips'):
            st.info(f"🌤️ {course['weather_tips']}")
        
        # 지도 + 일정 레이아웃
        map_col, itinerary_col = st.columns([2, 1])
        
        with map_col:
            # 모든 장소 추출
            all_places = []
            order = 1
            for day_info in course.get('days', []):
                for place in day_info.get('places', []):
                    all_places.append({
                        'lat': place.get('lat', 0),
                        'lng': place.get('lng', 0),
                        'name': place.get('name', ''),
                        'order': order,
                        'time': place.get('time', ''),
                        'day': day_info.get('day', 1)
                    })
                    order += 1
            
            kakao_js_key = st.session_state.get('kakao_js_key', '')
            
            if all_places and kakao_js_key:
                # 카카오맵 사용 (HTTPS 수정 버전)
                center_lat = sum(p['lat'] for p in all_places) / len(all_places)
                center_lng = sum(p['lng'] for p in all_places) / len(all_places)
                
                # 일자별 색상
                day_colors = ['#B8956B', '#7C9885', '#8B7355', '#6B8E9B', '#9B6B8E']
                
                # 마커 데이터 JSON
                markers_json = json.dumps(all_places, ensure_ascii=False)
                
                kakao_map_html = f"""
                <!DOCTYPE html>
                <html>
                <head>
                    <meta charset="utf-8">
                    <meta http-equiv="Content-Security-Policy" content="upgrade-insecure-requests">
                    <style>
                        * {{ margin: 0; padding: 0; }}
                        #map {{ width: 100%; height: 500px; border-radius: 12px; background: #f5f5f5; }}
                        #loading {{ 
                            position: absolute; top: 50%; left: 50%; 
                            transform: translate(-50%, -50%);
                            color: #888; font-family: sans-serif; text-align: center;
                            padding: 20px;
                        }}
                    </style>
                </head>
                <body>
                    <div id="map"><div id="loading">🗺️ 지도 로딩중...</div></div>
                    
                    <script>
                        var places = {markers_json};
                        var dayColors = {json.dumps(day_colors)};
                        var centerLat = {center_lat};
                        var centerLng = {center_lng};
                        var kakaoKey = '{kakao_js_key}';
                        
                        function initMap() {{
                            var mapContainer = document.getElementById('map');
                            mapContainer.innerHTML = '';
                            
                            var mapOption = {{
                                center: new kakao.maps.LatLng(centerLat, centerLng),
                                level: 7
                            }};
                            
                            var map = new kakao.maps.Map(mapContainer, mapOption);
                            
                            var zoomControl = new kakao.maps.ZoomControl();
                            map.addControl(zoomControl, kakao.maps.ControlPosition.RIGHT);
                            
                            var bounds = new kakao.maps.LatLngBounds();
                            var linePaths = {{}};
                            
                            places.forEach(function(place, index) {{
                                var position = new kakao.maps.LatLng(place.lat, place.lng);
                                bounds.extend(position);
                                
                                var dayIdx = (place.day || 1) - 1;
                                var color = dayColors[dayIdx % dayColors.length];
                                
                                var content = '<div style="' +
                                    'background:' + color + ';' +
                                    'color:white;' +
                                    'width:32px;height:32px;' +
                                    'border-radius:50%;' +
                                    'display:flex;align-items:center;justify-content:center;' +
                                    'font-size:14px;font-weight:bold;' +
                                    'border:3px solid white;' +
                                    'box-shadow:0 2px 8px rgba(0,0,0,0.3);' +
                                    '">' + place.order + '</div>';
                                
                                var overlay = new kakao.maps.CustomOverlay({{
                                    position: position,
                                    content: content,
                                    yAnchor: 0.5
                                }});
                                overlay.setMap(map);
                                
                                var marker = new kakao.maps.Marker({{
                                    position: position,
                                    map: map,
                                    opacity: 0
                                }});
                                
                                var infowindow = new kakao.maps.InfoWindow({{
                                    content: '<div style="padding:8px;font-size:13px;min-width:120px;">' +
                                             '<b>' + place.order + '. ' + place.name + '</b><br>' +
                                             '<span style="color:#888;">🕐 ' + (place.time || '') + '</span></div>'
                                }});
                                
                                kakao.maps.event.addListener(marker, 'mouseover', function() {{
                                    infowindow.open(map, marker);
                                }});
                                kakao.maps.event.addListener(marker, 'mouseout', function() {{
                                    infowindow.close();
                                }});
                                
                                var day = place.day || 1;
                                if (!linePaths[day]) {{
                                    linePaths[day] = [];
                                }}
                                linePaths[day].push(position);
                            }});
                            
                            var prevLastPoint = null;
                            Object.keys(linePaths).sort().forEach(function(day) {{
                                var dayIdx = parseInt(day) - 1;
                                var color = dayColors[dayIdx % dayColors.length];
                                var path = linePaths[day];
                                
                                if (prevLastPoint) {{
                                    var connectLine = new kakao.maps.Polyline({{
                                        path: [prevLastPoint, path[0]],
                                        strokeWeight: 3,
                                        strokeColor: '#999',
                                        strokeOpacity: 0.5,
                                        strokeStyle: 'dashed'
                                    }});
                                    connectLine.setMap(map);
                                }}
                                
                                if (path.length > 1) {{
                                    var polyline = new kakao.maps.Polyline({{
                                        path: path,
                                        strokeWeight: 4,
                                        strokeColor: color,
                                        strokeOpacity: 0.8,
                                        strokeStyle: 'solid'
                                    }});
                                    polyline.setMap(map);
                                }}
                                
                                prevLastPoint = path[path.length - 1];
                            }});
                            
                            if (places.length > 0) {{
                                map.setBounds(bounds);
                            }}
                        }}
                        
                        function loadKakaoMap() {{
                            if (!kakaoKey || kakaoKey.trim() === '') {{
                                document.getElementById('map').innerHTML = 
                                    '<div id="loading">⚠️ 카카오맵 API 키가 설정되지 않았습니다.</div>';
                                return;
                            }}
                            
                            var script = document.createElement('script');
                            script.type = 'text/javascript';
                            script.src = 'https://dapi.kakao.com/v2/maps/sdk.js?appkey=' + kakaoKey + '&autoload=false';
                            
                            script.onload = function() {{
                                try {{
                                    if (typeof kakao === 'undefined' || typeof kakao.maps === 'undefined') {{
                                        throw new Error('Kakao maps SDK not loaded');
                                    }}
                                    kakao.maps.load(initMap);
                                }} catch (e) {{
                                    console.error('Kakao maps init error:', e);
                                    document.getElementById('map').innerHTML = 
                                        '<div id="loading" style="text-align:center; padding:20px;">' +
                                        '<p>⚠️ 카카오맵 초기화 실패</p>' +
                                        '<p style="font-size:12px; color:#888; margin-top:10px;">' + 
                                        e.message + '</p></div>';
                                }}
                            }};
                            
                            script.onerror = function(e) {{
                                console.error('Script load error:', e);
                                document.getElementById('map').innerHTML = 
                                    '<div id="loading" style="text-align:center; padding:20px;">' +
                                    '<p>⚠️ 카카오맵 로드 실패</p>' +
                                    '<p style="font-size:11px; color:#888; margin-top:10px;">' +
                                    '1. API 키 확인: ' + kakaoKey.substring(0, 8) + '...<br>' +
                                    '2. 도메인 등록 확인 (developers.kakao.com)<br>' +
                                    '3. https://*.streamlit.app 등록 필수</p>' +
                                    '</div>';
                            }};
                            
                            document.head.appendChild(script);
                        }}
                        
                        loadKakaoMap();
                    </script>
                </body>
                </html>
                """
                
                components.html(kakao_map_html, height=520, scrolling=False)
            
            elif all_places:
                # 카카오 API 키 없으면 Folium 폴백
                st.caption("💡 카카오맵 API 키를 입력하면 더 나은 지도를 볼 수 있어요!")
                
                center_lat = sum(p['lat'] for p in all_places) / len(all_places)
                center_lng = sum(p['lng'] for p in all_places) / len(all_places)
                
                course_map = folium.Map(
                    location=[center_lat, center_lng],
                    zoom_start=12,
                    tiles='cartodbpositron'
                )
                
                day_colors = ['#B8956B', '#7C9885', '#8B7355', '#6B8E9B', '#9B6B8E']
                
                for place in all_places:
                    day_idx = place.get('day', 1) - 1
                    color = day_colors[day_idx % len(day_colors)]
                    
                    icon_html = f'''
                    <div style="
                        background: {color};
                        color: white;
                        width: 28px; height: 28px;
                        border-radius: 50%;
                        display: flex; align-items: center; justify-content: center;
                        font-size: 13px; font-weight: bold;
                        border: 3px solid white;
                        box-shadow: 0 2px 8px rgba(0,0,0,0.3);
                    ">{place['order']}</div>
                    '''
                    
                    folium.Marker(
                        location=[place['lat'], place['lng']],
                        popup=f"<b>{place['order']}. {place['name']}</b><br>🕐 {place['time']}",
                        icon=folium.DivIcon(
                            html=icon_html,
                            icon_size=(28, 28),
                            icon_anchor=(14, 14)
                        )
                    ).add_to(course_map)
                
                if len(all_places) > 1:
                    points = [[p['lat'], p['lng']] for p in all_places]
                    folium.PolyLine(points, weight=4, color='#B8956B', opacity=0.8).add_to(course_map)
                
                if len(all_places) > 1:
                    bounds = [[p['lat'], p['lng']] for p in all_places]
                    course_map.fit_bounds(bounds, padding=[30, 30])
                
                st_folium(course_map, width=None, height=500, key="course_map")
            else:
                st.warning("표시할 장소가 없습니다.")
        
        with itinerary_col:
            st.markdown("### 📅 일정표")
            
            container = st.container(height=450)
            with container:
                for day_info in course.get('days', []):
                    day_num = day_info.get('day', 1)
                    theme = day_info.get('theme', '')
                    places_list = day_info.get('places', [])
                    
                    st.markdown(f"""
                    <div style="background: #FAF6F0; padding: 0.75rem; border-radius: 10px; 
                                margin-bottom: 0.75rem; border-left: 4px solid #B8956B;">
                        <p style="color: #5C4B3A; font-weight: 600; margin: 0;">
                            Day {day_num}
                        </p>
                        <p style="color: #8B7355; font-size: 0.85rem; margin: 0;">
                            {theme}
                        </p>
                    </div>
                    """, unsafe_allow_html=True)
                    
                    for idx, place in enumerate(places_list):
                        time = place.get('time', '')
                        name = place.get('name', '')
                        duration = place.get('duration_min', 60)
                        activity = place.get('activity', '')
                        tips = place.get('tips', '')
                        travel_info = place.get('travel_info', '')
                        category = place.get('category', '')
                        
                        # 카테고리별 이모지
                        category_emoji = {
                            '카페': '☕',
                            '맛집': '🍽️',
                            '관광지': '🏛️',
                            '쇼핑': '🛍️',
                            '자연': '🌿',
                            '액티비티': '🎢'
                        }.get(category, '📍')
                        
                        st.markdown(f"""
                        <div style="background: white; padding: 0.75rem; border-radius: 8px; 
                                    margin-bottom: 0.5rem; border: 1px solid #EDE6DC;">
                            <div style="display: flex; justify-content: space-between; align-items: center;">
                                <span style="color: #B8956B; font-weight: 600; font-size: 0.9rem;">
                                    {time}
                                </span>
                                <div>
                                    {f'<span style="background: #F5EDE4; color: #8B7355; padding: 0.15rem 0.4rem; border-radius: 8px; font-size: 0.7rem; margin-right: 0.3rem;">{category}</span>' if category else ''}
                                    <span style="color: #8B7355; font-size: 0.75rem;">
                                        약 {duration}분
                                    </span>
                                </div>
                            </div>
                            <p style="color: #5C4B3A; font-weight: 600; margin: 0.3rem 0; font-size: 0.95rem;">
                                {category_emoji} {name}
                            </p>
                            <p style="color: #8B7355; font-size: 0.8rem; margin: 0;">
                                {activity}
                            </p>
                            {'<p style="color: #7C9885; font-size: 0.75rem; margin: 0.3rem 0 0 0;">💡 ' + tips + '</p>' if tips else ''}
                        </div>
                        """, unsafe_allow_html=True)
                        
                        # 다음 장소까지 이동 정보 표시
                        if idx < len(places_list) - 1 and travel_info:
                            st.markdown(f"""
                            <div style="text-align: center; padding: 0.3rem 0; color: #999; font-size: 0.75rem;">
                                🚗 {travel_info}
                            </div>
                            """, unsafe_allow_html=True)
                        elif idx < len(places_list) - 1:
                            st.markdown("""
                            <div style="text-align: center; padding: 0.2rem 0; color: #ccc;">
                                ↓
                            </div>
                            """, unsafe_allow_html=True)
                    
                    st.markdown("<div style='height: 0.5rem;'></div>", unsafe_allow_html=True)
        
        # 준비물 리스트
        if course.get('packing_list'):
            st.markdown("### 🎒 준비물")
            packing_html = " ".join([
                f'<span style="background: #FAF6F0; color: #5C4B3A; padding: 0.3rem 0.8rem; '
                f'border-radius: 20px; margin-right: 0.5rem; font-size: 0.85rem; '
                f'border: 1px solid #EDE6DC;">✓ {item}</span>'
                for item in course['packing_list']
            ])
            st.markdown(f'<div style="margin-top: 0.5rem;">{packing_html}</div>', unsafe_allow_html=True)


# ============ 메인 실행 ============
def main():
    load_styles()
    
    if is_logged_in():
        render_main_app()
    else:
        render_auth_page()


if __name__ == "__main__":
    main()