# 🚀 AI 챗봇 배포 가이드

## 📋 배포 준비 완료!

모든 필수 파일이 준비되었습니다:
- ✅ `requirements.txt` - Python 패키지 목록
- ✅ `.streamlit/config.toml` - Streamlit 설정
- ✅ `packages.txt` - 시스템 패키지 (Playwright용)
- ✅ `.gitignore` - Git 제외 파일
- ✅ `README.md` - 프로젝트 설명

---

## 🌐 Streamlit Community Cloud 배포 (무료)

### 1단계: GitHub 리포지토리 생성

1. **GitHub에 로그인**
   - https://github.com

2. **새 리포지토리 생성**
   - 오른쪽 상단 `+` → `New repository`
   - Repository name: `ai-chatbot`
   - Public 선택
   - `Create repository` 클릭

### 2단계: 코드 업로드

```bash
# CHATBOT 폴더로 이동
cd C:/son/phython/CHATBOT

# Git 초기화 (처음만)
git init

# 모든 파일 추가
git add .

# 커밋
git commit -m "Initial commit: AI Chatbot with News Search"

# GitHub 연결 (본인의 username으로 변경)
git remote add origin https://github.com/YOUR_USERNAME/ai-chatbot.git

# 업로드
git branch -M main
git push -u origin main
```

### 3단계: Streamlit Cloud 연결

1. **Streamlit Cloud 접속**
   - https://share.streamlit.io

2. **GitHub 계정으로 로그인**

3. **New app 클릭**

4. **설정 입력**
   - Repository: `YOUR_USERNAME/ai-chatbot`
   - Branch: `main`
   - Main file path: `app.py`

5. **Advanced settings → Secrets 추가**
   ```toml
   GMS_KEY = "your_actual_gms_key_here"
   GMS_API_BASE = "https://gms.ssafy.io/gmsapi/api.openai.com/v1"
   ```

6. **Deploy! 클릭**

---

## 🔑 환경 변수 설정 (중요!)

### Streamlit Cloud Secrets 설정

배포 시 `.env` 파일은 업로드되지 않으므로, Streamlit Cloud의 Secrets 기능을 사용합니다:

1. 앱 배포 후 **Settings** → **Secrets** 이동
2. 다음 내용 입력:
   ```toml
   GMS_KEY = "여기에_실제_GMS_키_입력"
   GMS_API_BASE = "https://gms.ssafy.io/gmsapi/api.openai.com/v1"
   ```
3. **Save** 클릭

---

## ⚠️ 주의사항

### 1. 크롤링 제한
- Streamlit Cloud는 일부 크롤링이 제한될 수 있습니다
- RSS 기반 검색은 정상 작동합니다
- Playwright 크롤링은 리소스 제약으로 느릴 수 있습니다

### 2. 데이터베이스
- SQLite DB는 재시작 시 초기화될 수 있습니다
- 영구 저장이 필요하면 외부 DB 사용 권장

### 3. 무료 플랜 제한
- Sleep mode: 7일간 미사용 시 슬립
- CPU/메모리: 제한된 리소스
- 트래픽: 무제한이지만 속도 제한 있음

---

## 🔧 대안 배포 방법

### Heroku (유료)
```bash
# Procfile 생성
echo "web: streamlit run app.py --server.port=$PORT --server.address=0.0.0.0" > Procfile

# 배포
heroku create your-app-name
git push heroku main
```

### Docker + AWS/GCP
```dockerfile
FROM python:3.11
WORKDIR /app
COPY . .
RUN pip install -r requirements.txt
RUN playwright install chromium
EXPOSE 8501
CMD ["streamlit", "run", "app.py"]
```

---

## 📱 배포 후 확인사항

✅ 기본 챗봇 응답이 작동하는지  
✅ 뉴스 검색이 작동하는지  
✅ AI 요약이 표시되는지  
✅ 저장된 기사가 보이는지  
✅ 토큰 사용량이 표시되는지  

---

## 🐛 문제 해결

### 1. "Module not found" 에러
→ `requirements.txt`에 패키지 추가 후 재배포

### 2. GMS API 키 에러
→ Secrets에 올바른 키가 입력되었는지 확인

### 3. Playwright 오류
→ `packages.txt`에 `chromium` 추가되었는지 확인

### 4. 느린 응답 속도
→ 무료 플랜의 리소스 제한 - 유료 플랜 고려

---

## 🎉 배포 완료!

배포가 완료되면:
1. 공유 가능한 URL 생성됨 (예: `https://your-app.streamlit.app`)
2. 누구나 접속 가능
3. 자동 SSL 인증서 적용
4. GitHub push 시 자동 재배포

**축하합니다! 🎊**
