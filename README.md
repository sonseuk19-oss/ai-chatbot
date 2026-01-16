# 🤖 AI 챗봇 (Streamlit + GMS GPT-5 Nano + Google News)

Streamlit으로 만들어진 AI 챗봇으로, SSAFY의 GMS (GPT-5 nano) 모델을 사용하고 Google News RSS를 통해 최신 뉴스를 수집·저장할 수 있습니다.

## 📋 기능

- **AI 대화**: GMS의 GPT-5 nano 모델을 이용한 자연스러운 대화
- **자동 기사 검색**: 사용자 입력에서 기사 검색 의도 자동 감지
- **Google News 통합**: RSS 기반 뉴스 수집 및 검색
- **기사 저장**: SQLite를 이용한 기사 영구 저장
- **검색 통계**: 저장된 기사 및 검색 히스토리 조회
- **대화 히스토리**: 이전 대화 내용 자동 유지
- **시스템 프롬프트**: 커스터마이징을 통한 챗봇 성격 설정
- **환경 변수 보안**: GMS API Key를 환경 변수로 안전 관리

## 🚀 설치 및 실행

### 1. 환경 변수 설정

`.env` 파일을 생성하고 GMS API Key를 설정합니다:

```bash
# .env.example을 참고하여 .env 파일 생성
cp .env.example .env
```

`.env` 파일 편집:
```
GMS_KEY=your_actual_gms_key_here
GMS_API_BASE=https://gms.ssafy.io/gmsapi/api.openai.com/v1
```

> ⚠️ **보안**: `.env` 파일을 절대 GitHub에 커밋하지 마세요. `.gitignore`에 자동으로 추가되어 있습니다.

### 2. 의존성 설치

```bash
pip install -r requirements.txt
```

### 3. 애플리케이션 실행

```bash
streamlit run app.py
```

브라우저가 자동으로 열리거나, http://localhost:8501 에서 접속할 수 있습니다.

## 📁 파일 구조

```
CHATBOT/
├── app.py                    # 메인 Streamlit 애플리케이션
├── config.py                 # 환경 변수 및 설정 관리
├── llm_handler.py            # GMS API 상호작용
├── news_collector.py         # Google News RSS 수집
├── news_handler.py           # 기사 검색 의도 감지 및 처리
├── database.py               # SQLite 기사 저장 관리
├── news_scheduler.py         # 정기적 기사 수집 스케줄러
├── requirements.txt          # 의존성 목록
├── .env.example              # 환경 변수 예시
├── .env                      # 실제 환경 변수 (git 제외)
├── .gitignore                # Git 무시 파일
├── news_data.db              # SQLite 데이터베이스 (자동 생성)
└── README.md                 # 이 파일
```

## 🔧 주요 기능 설명

### 1. LLM Handler (`llm_handler.py`)
- GMS API와의 통신 관리
- 대화 히스토리 유지
- developer 역할을 통한 성격 지정
- 뉴스 컨텍스트 자동 통합

### 2. News Collector (`news_collector.py`)
- Google News RSS 피드 파싱
- 키워드 기반 뉴스 검색
- 뉴스 정보 포맷팅 (HTML 제거, 요약 추출)

### 3. News Handler (`news_handler.py`)
- 사용자 입력에서 기사 검색 의도 자동 감지
- 키워드 기반 검색 쿼리 추출
- 기사 검색 vs 일반 대화 자동 분류

### 4. Database (`database.py`)
- SQLite를 이용한 기사 영구 저장
- 검색 히스토리 관리
- 기사 조회 및 통계 기능
- 오래된 기사 자동 정리

### 5. News Scheduler (`news_scheduler.py`) ⭐ 확장 기능
- 정기적 기사 수집 스케줄링
- 매일/매시간/분 단위 수집 지원
- 백그라운드 스레드에서 실행

### 6. Config (`config.py`)
- 환경 변수 로드 및 검증
- GMS API Key 안전 관리
- 모델 설정 중앙화

## 🌍 환경 변수

| 변수명 | 설명 | 필수 여부 |
|--------|------|---------|
| `GMS_KEY` | GMS API Key | ✅ 필수 |
| `GMS_API_BASE` | API 엔드포인트 | ❌ 선택 |

## 💡 사용 방법

### 기본 대화
1. 챗봇창에서 메시지 입력
2. 자동으로 문맥을 유지하며 대화

### 자동 기사 검색
사용자가 다음과 같은 표현을 사용하면 자동으로 기사가 검색됩니다:
```
- "최근 AI 뉴스 알려줘"
- "파이썬 기사 찾아줘"
- "요즘 기술 소식 뭐가 있어?"
- "2024 경제 뉴스 검색해"
```

### 저장된 기사 조회
1. 사이드바 → "정보" 탭
2. "📚 저장된 기사 조회" 섹션에서 확인
3. 각 기사의 요약 및 링크 제공

### 검색 통계 확인
1. 사이드바 → "정보" 탭
2. "📊 검색 통계" 섹션에서 다음 정보 확인:
   - 저장된 기사 수
   - 검색 횟수
   - 최다 검색 키워드

## 🔐 보안 주의사항

- ❌ **절대 금지**: 코드에 직접 API Key 작성
- ✅ **권장**: 환경 변수 또는 `.env` 파일 사용
- ✅ **필수**: `.env` 파일을 `.gitignore`에 추가

## 🐛 트러블슈팅

### API Key 오류
```
ValueError: GMS_KEY 환경 변수가 설정되지 않았습니다.
```
→ `.env` 파일을 확인하고 올바른 GMS_KEY를 입력했는지 확인하세요.

### 뉴스 검색 실패
→ 인터넷 연결을 확인하고, Google News RSS가 접근 가능한지 확인하세요.

## 📚 참고자료

- [Streamlit 공식 문서](https://docs.streamlit.io/)
- [GMS API 문서](https://gms.ssafy.io/)
- [Feedparser 문서](https://feedparser.readthedocs.io/)

## 📝 라이센스

이 프로젝트는 자유롭게 사용할 수 있습니다.

---

**작성일**: 2026년 1월 16일  
**마지막 업데이트**: 2026년 1월 16일
