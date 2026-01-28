# 📍 PinMemory - 여행 추억 지도

> 사진 속 순간들을 지도 위에 기록하는 감성 여행 다이어리

<div align="center">
  <img src="https://via.placeholder.com/800x400/FAF6F0/5C4B3A?text=PinMemory" alt="PinMemory Banner" />
</div>

## ✨ 주요 기능

- **📸 사진 GPS 자동 추출**: 스마트폰으로 찍은 사진의 위치 정보를 자동으로 읽어 지도에 핀으로 표시
- **🗺️ 네이버 지도 연동**: 익숙한 네이버 지도에서 내 여행 기록을 한눈에
- **📝 일기 작성**: 각 장소에서의 추억을 글로 기록
- **🔐 개인 계정**: 나만의 추억은 나만 볼 수 있게
- **🤖 AI 도우미**: OpenAI를 활용한 똑똑한 기능들

## 🚀 설치 방법

### 1. 프로젝트 클론
```bash
git clone <your-repo-url>
cd travel-memory-app
```

### 2. 가상환경 설정 (권장)
```bash
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
```

### 3. 의존성 설치
```bash
pip install -r requirements.txt
```

### 4. 환경 변수 설정
```bash
cp .env.example .env
```

`.env` 파일을 열어 API 키들을 입력:

```env
# Naver Cloud Platform - Map API (필수)
NAVER_MAP_CLIENT_ID=your_naver_map_client_id

# OpenAI API (선택 - AI 기능 사용 시)
OPENAI_API_KEY=your_openai_api_key
```

### 5. 실행
```bash
streamlit run app.py
```

브라우저에서 `http://localhost:8501` 접속

---

## 🔑 API 키 발급 방법

### Naver Map API (필수)
1. [Naver Cloud Platform](https://www.ncloud.com/) 접속
2. 콘솔 → AI·Application Service → AI·NAVER API → Application 등록
3. Maps → Web Dynamic Map 사용 설정
4. 서비스 URL 등록:
   - `http://localhost:8501`
   - `http://127.0.0.1:8501`
5. Client ID 복사 → `.env` 파일에 입력

### OpenAI API (선택)
1. [OpenAI Platform](https://platform.openai.com/) 접속
2. API Keys → Create new secret key
3. 키 복사 → `.env` 파일에 입력

---

## 🤖 AI 기능 활용 아이디어

현재 구현된 기능:
- **🪄 일기 자동 생성**: 사진을 분석해서 감성적인 일기 초안 작성
- **📍 장소 추측**: 사진 속 배경을 분석해서 장소 추측
- **🏷️ 자동 태그**: 사진의 분위기, 활동, 장소 유형 태그 생성
- **✨ 일기 다듬기**: 작성한 일기를 더 감성적으로 보정

### 💡 추가 활용 아이디어

1. **여행 요약 에세이 생성**
   - 여러 기록을 종합해서 전체 여행을 요약하는 감성 글 작성
   - "제주도 3박 4일 여행기" 같은 형식의 에세이 자동 생성

2. **사진 속 음식/장소 인식**
   - 음식 사진 → 메뉴명, 맛집 정보 추천
   - 랜드마크 → 관광지 정보 제공

3. **여행 루트 추천**
   - 기존 기록 기반으로 "비슷한 여행지 추천"
   - "다음엔 여기 어때요?" 기능

4. **추억 퀴즈**
   - "이 사진은 어디서 찍었을까요?" 퀴즈 생성
   - 연말에 1년간의 여행 회고 퀴즈

5. **날씨/계절 분석**
   - 사진 분석으로 날씨/계절 추측
   - "작년 이맘때 여기 갔었네!" 리마인드

6. **여행 통계 & 인사이트**
   - "가장 많이 방문한 지역", "선호하는 여행 스타일" 분석
   - 연간/월간 여행 리포트 생성

7. **음성 일기**
   - Whisper API로 음성 → 텍스트 변환
   - 여행 중 간편하게 음성으로 일기 기록

8. **사진 캡션 생성**
   - SNS 업로드용 감성 캡션 자동 생성
   - 해시태그 추천

---

## 📱 앱 이름 추천

현재 이름: **PinMemory** (핀메모리)

### 다른 후보들:

| 이름 | 의미 | 느낌 |
|------|------|------|
| **FootPrint** | 발자국 | 여행의 흔적을 남긴다는 의미 |
| **WanderLog** | 방랑 기록 | 여행 로그의 느낌 |
| **PinDiary** | 핀 일기 | 지도 + 일기의 조합 |
| **MemoryMap** | 추억 지도 | 직관적인 서비스 설명 |
| **TravelPin** | 여행 핀 | 심플하고 명확 |
| **Memento** | 기념품 | 라틴어, 고급스러운 느낌 |
| **WayMark** | 길표지 | 여행길의 이정표 |
| **PinNote** | 핀 노트 | 위치 기반 메모 |
| **JourneyMark** | 여정의 표시 | 여행 여정을 표시 |
| **SpotStory** | 장소 이야기 | 각 장소의 스토리 |

### 한글 이름 아이디어:
- **핀추억** - 직관적
- **발자국** - 감성적
- **여기였어** - 친근함
- **추억지도** - 명확함
- **그날거기** - 회상의 느낌

---

## 🎨 디자인 컨셉

- **메인 컬러**: 화이트 (#FDFCFA)
- **포인트 컬러**: 베이지 (#B8956B, #EDE6DC)
- **텍스트**: 다크 브라운 (#5C4B3A)
- **톤앤매너**: 따뜻하고 감성적인, 빈티지 다이어리 느낌

---

## 📁 프로젝트 구조

```
travel-memory-app/
├── app.py              # 메인 Streamlit 앱
├── auth.py             # 인증 모듈
├── database.py         # SQLite 데이터베이스
├── utils.py            # 유틸리티 (GPS 추출 등)
├── ai_features.py      # OpenAI 기능
├── requirements.txt    # 의존성
├── .env.example        # 환경변수 템플릿
├── .gitignore          # Git 제외 파일
├── README.md           # 프로젝트 설명
└── data/
    ├── travel_memories.db  # SQLite DB (자동 생성)
    └── uploads/            # 업로드 파일 (선택)
```

---

## 🛠️ 기술 스택

- **Frontend**: Streamlit
- **Backend**: Python
- **Database**: SQLite
- **Map**: Naver Maps JavaScript API
- **AI**: OpenAI GPT-4o
- **Image Processing**: Pillow, piexif

---

## 📝 라이선스

MIT License

---

## 🙋‍♂️ 문의

질문이나 제안이 있으시면 이슈를 남겨주세요!
