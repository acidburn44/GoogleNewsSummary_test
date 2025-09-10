# Google AI News Scraper with Gemini Summary & HTML Export

구글 뉴스에서 AI 관련 기사를 검색하고 상위 5개 기사의 제목, URL, **Gemini 요약**을 Markdown과 **HTML 파일**로 정리해주는 Python 스크립트입니다.

## 🚀 주요 기능

- 구글 뉴스에서 "AI" 키워드로 검색
- 상위 5개 뉴스 기사 수집
- 기사 제목, URL, 출처, 발행시간 추출
- **🤖 기사 본문 추출 및 Google Gemini를 이용한 핵심 요약 생성**
- Markdown 형식으로 깔끔하게 정리하여 파일 저장
- **📄 전문적인 스타일의 HTML 파일 자동 생성**

## 📋 필요 조건

- Python 3.6 이상
- 인터넷 연결
- **Google Gemini API 키** (AI 요약 기능 사용 시)

## 🔧 설치 방법

1. **저장소 클론 또는 파일 다운로드**
   ```bash
   # 현재 디렉토리에 파일들이 있다고 가정
   ```

2. **필요한 라이브러리 설치**
   ```bash
   pip install -r requirements.txt
   ```

   또는 개별 설치:
   ```bash
   pip install requests beautifulsoup4 lxml google-generativeai markdown
   ```

3. **Google Gemini API 키 설정** (요약 기능 사용 시)
   
   다음 중 하나의 방법으로 API 키를 설정하세요:
   
   **방법 1: 환경변수 설정 (권장)**
   ```bash
   export GEMINI_API_KEY="your-gemini-api-key-here"
   ```
   
   **방법 2: 코드에서 직접 설정**
   ```python
   # google_ai_news_scraper.py에서
   scraper = GoogleNewsScraperAI(gemini_api_key="your-gemini-api-key-here")
   ```
   
   **Gemini API 키 발급 방법:**
   1. [Google AI Studio](https://makersuite.google.com/app/apikey)에 접속
   2. Google 계정으로 로그인
   3. "Create API Key" 클릭하여 새 API 키 생성
   4. 생성된 키를 복사하여 환경변수에 설정

## 🎯 사용 방법

### 기본 사용법

```bash
python google_ai_news_scraper.py
```

실행하면 자동으로:
1. 구글 뉴스에서 "AI" 키워드로 검색
2. 상위 5개 기사 정보 수집
3. **각 기사의 본문 추출 및 Google Gemini로 요약 생성**
4. `ai_news_YYYYMMDD_HHMMSS.md` 형식의 Markdown 파일 생성
5. **동일한 내용의 HTML 파일 자동 생성**

### 실행 예시

```bash
$ python google_ai_news_scraper.py

🤖 Google AI News Scraper with Gemini Summary 시작
============================================================
✅ Gemini API 키가 설정되었습니다.

구글 뉴스에서 'AI' 검색 중...
총 105개의 기사를 찾았습니다.
1. 오픈AI 코리아 공식 출범..."한국의 AI 대전환을 위한 파트너 될 것"
2. 오픈AI 한국법인 설립…"AX 여정 함께하겠다"
3. 오픈AI, 韓 AI 생태계 정조준…탑다운·바텀업 '투트랙' 공략
4. 중동에서 더 가볍고 성능 좋은 AI 나왔다...UAE, 자체 AI 개발
5. [카드뉴스]AI, 사이버 전쟁의 양날의 검… 보안 수호자이자 침투자가 되는 이유

📄 기사 본문 추출 및 요약 생성 중...

1/5: 오픈AI 코리아 공식 출범..."한국의 AI 대전환을 위한 파트너 될 것"...
  📖 본문 추출 중...
  ✅ 본문 추출 완료 (1250자)
  🤖 Gemini 요약 생성 중...
  ✅ 요약 생성 완료

2/5: 오픈AI 한국법인 설립…"AX 여정 함께하겠다"...
  📖 본문 추출 중...
  ✅ 본문 추출 완료 (980자)
  🤖 Gemini 요약 생성 중...
  ✅ 요약 생성 완료

📝 Markdown 파일로 저장 중...
✅ Markdown 파일이 성공적으로 저장되었습니다: ai_news_20250910_152409.md
📁 파일 경로: /Users/1109571/Documents/VibeCoding_Study/ai_news_20250910_152409.md

📄 HTML 파일로 변환 중...
📄 HTML 변환 중: ai_news_20250910_152409.md → ai_news_20250910_152409.html
✅ HTML 변환 완료: ai_news_20250910_152409.html
📁 HTML 파일 경로: /Users/1109571/Documents/VibeCoding_Study/ai_news_20250910_152409.html
💡 브라우저에서 열어서 '인쇄 → PDF로 저장'으로 PDF 파일을 만들 수 있습니다.

✨ 작업 완료!
📋 생성된 파일:
  📝 Markdown: ai_news_20250910_152409.md
  🌐 HTML: ai_news_20250910_152409.html
  💡 HTML 파일을 브라우저에서 열어 PDF로 인쇄할 수 있습니다.
```

## 📄 출력 파일 형식

생성되는 Markdown 파일은 다음과 같은 구조를 가집니다:

```markdown
# AI 관련 뉴스 기사

검색 일시: 2024년 09월 10일 14시 30분
총 5개 기사

---

## 1. 오픈AI 코리아 공식 출범..."한국의 AI 대전환을 위한 파트너 될 것"

**출처:** AI타임스
**발행시간:** 2025-09-10T00:34:57Z
**URL:** [오픈AI 코리아 공식 출범..."한국의 AI 대전환을 위한 파트너 될 것"](https://news.google.com/articles/...)

### 📝 핵심 요약

오픈AI가 한국 시장에 공식 진출하며 한국법인을 설립했습니다. 한국의 디지털 혁신 역량과 기술 인프라를 높이 평가하며, 정부 및 기업과의 파트너십을 통해 AI 생태계 발전에 기여할 예정입니다. 교육, 의료, 제조업 등 다양한 분야에서 AI 솔루션을 제공하고, 한국의 AI 대전환을 적극 지원하겠다는 계획을 발표했습니다.

---

## 2. 오픈AI 한국법인 설립…"AX 여정 함께하겠다"

**출처:** 전자신문
**발행시간:** 2025-09-10T04:49:25Z
**URL:** [오픈AI 한국법인 설립…"AX 여정 함께하겠다"](https://news.google.com/articles/...)

### 📝 핵심 요약

오픈AI가 한국법인 설립을 통해 'AI Transformation(AX)' 여정을 함께 추진하겠다고 발표했습니다. 한국의 빠른 디지털 전환과 높은 기술 수용성을 인정하며, 국내 기업들의 AI 도입 및 활용을 전폭적으로 지원할 계획입니다.

---
...
```

## 📄 HTML 출력 특징

생성되는 HTML 파일은 다음과 같은 전문적인 특징을 가집니다:

- **반응형 디자인** (모바일/데스크톱 최적화)
- **한글 폰트** 지원 (Apple SD Gothic Neo, 맑은 고딕)
- **모던한 UI** (그림자, 둥근 모서리, 그라데이션)
- **컬러 코딩** (제목, 링크, 강조 텍스트)
- **인쇄 최적화** CSS 포함
- **접근성** 및 **사용자 경험** 최적화

## ⚙️ 커스터마이징

코드를 수정하여 다음과 같이 커스터마이징할 수 있습니다:

### 검색 키워드 변경
```python
# main() 함수에서
articles = scraper.search_google_news(query="머신러닝", num_results=5)
```

### 기사 개수 변경
```python
# 10개 기사 가져오기
articles = scraper.search_google_news(query="AI", num_results=10)
```

### 파일명 지정
```python
# 특정 파일명으로 저장
scraper.save_to_markdown(articles, filename="my_ai_news.md")
```

## 🛠️ 주요 클래스와 메서드

### `GoogleNewsScraperAI` 클래스

- `search_google_news(query, num_results)`: 구글 뉴스 검색
- `save_to_markdown(articles, filename)`: Markdown 파일로 저장

## ⚠️ 주의사항

1. **로봇 배제 정책**: 구글의 로봇 배제 정책을 준수하며, 과도한 요청을 방지하기 위해 요청 간격을 조절합니다.

2. **네트워크 의존성**: 인터넷 연결이 필요하며, 네트워크 상태에 따라 실행 시간이 달라질 수 있습니다.

3. **구조 변경**: 구글 뉴스의 HTML 구조가 변경될 경우 스크립트 수정이 필요할 수 있습니다.

4. **사용 제한**: 개인적인 용도로만 사용하시기 바랍니다.

## 🐛 문제 해결

### 일반적인 오류들

1. **ModuleNotFoundError**: 
   ```bash
   pip install -r requirements.txt
   ```

2. **네트워크 연결 오류**:
   - 인터넷 연결 상태 확인
   - 방화벽 설정 확인

3. **기사를 가져오지 못하는 경우**:
   - 구글 뉴스 사이트 접속 확인
   - User-Agent 헤더 업데이트 필요할 수 있음

## 📝 라이선스

이 프로젝트는 교육 목적으로 작성되었습니다. 상업적 용도로 사용 시 관련 법규를 확인하시기 바랍니다.

## 🤝 기여

버그 리포트나 기능 제안은 언제든 환영합니다!

---

**개발자**: AI Assistant  
**버전**: 1.0  
**최종 업데이트**: 2024.09.10
