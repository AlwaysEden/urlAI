# urlAI 빠른 시작 가이드

이 가이드를 따라 5분 안에 urlAI를 실행하세요!

## 📋 사전 요구사항

- **Python 3.9 이상**
- **Ollama** (로컬 LLM 실행용)
- **인터넷 연결**

## 🚀 빠른 시작

### 1. Ollama 설치 및 실행

#### macOS/Linux
```bash
# Ollama 설치
curl -fsSL https://ollama.com/install.sh | sh

# Ollama 서버 시작 (백그라운드)
ollama serve &

# llama3 모델 다운로드
ollama pull llama3
```

#### Windows
1. [Ollama 공식 사이트](https://ollama.com/)에서 설치 파일 다운로드
2. 설치 후 자동으로 서비스 시작됨
3. 명령 프롬프트에서 실행:
```bash
ollama pull llama3
```

#### WSL (Windows Subsystem for Linux)
```bash
# WSL 환경에서 직접 Ollama 설치 및 실행

# Ollama 설치
curl -fsSL https://ollama.com/install.sh | sh

# Ollama 서버 시작 (백그라운드)
ollama serve &

# llama3 모델 다운로드
ollama pull llama3
```

### 2. 프로젝트 클론 및 설정

```bash
# 프로젝트 디렉토리로 이동
cd urlAI

# 가상환경 생성 (선택사항이지만 권장)
python -m venv venv

# 가상환경 활성화
# Linux/macOS:
source venv/bin/activate
# Windows:
venv\Scripts\activate

# 의존성 설치
pip install -r requirements.txt
```

### 3. 애플리케이션 실행

```bash
streamlit run app.py
```

브라우저가 자동으로 열리고 `http://localhost:8501`로 접속됩니다.

### 4. 사용 방법

1. **URL 입력**: 요약하고 싶은 웹페이지 URL을 입력하세요
2. **고급 설정 (선택사항)**: 사이드바에서 타임아웃과 최대 길이를 조정할 수 있습니다
3. **요약 생성**: "요약하기" 버튼을 클릭하세요
4. **결과 확인**: 구조화된 요약 결과를 확인하세요

## 🧪 테스트

설치가 제대로 되었는지 확인하려면:

```bash
# Ollama 연결 테스트
python test_connection.py

# 페처 테스트
python test_fetcher.py

# 요약기 테스트
python test_summarizer.py
```

## ⚙️ 설정 커스터마이징

`config.py` 파일을 편집하여 설정을 변경할 수 있습니다:

```python
# 페처 타입 변경
FETCHER_TYPE = 'requests'  # 또는 'playwright', 'mcp'

# 요약기 타입 변경
SUMMARIZER_TYPE = 'ollama'  # 또는 'openai', 'anthropic'

# Ollama 모델 변경
OLLAMA_MODEL = 'llama3'  # 또는 'qwen2.5:7b', 'llama3.2', 'mistral' 등

# 타임아웃 설정
FETCH_TIMEOUT = 30  # 초
OLLAMA_TIMEOUT = 60  # 초

# 최대 콘텐츠 길이 (기본값, 모델별로 자동 조정됨)
MAX_CONTENT_LENGTH = 8000  # 토큰

# 모델별 컨텍스트 길이는 자동으로 감지됩니다
# Qwen 2.5: 128K 토큰 (약 163,200자)
# Llama 3.2/3.1: 128K 토큰
# Mistral: 32K 토큰
```

설정 변경 후:
```bash
# 설정 검증
python config.py
```

## 🔧 문제 해결

### Ollama 연결 오류
```
Error: Ollama 서버에 연결할 수 없습니다
```

**해결 방법:**
1. Ollama가 실행 중인지 확인: `ps aux | grep ollama`
2. Ollama 재시작: `ollama serve`
3. 포트 11434가 사용 중인지 확인: `lsof -i :11434` 또는 `netstat -tlnp | grep 11434`
4. 필요시 `config.py`의 `OLLAMA_BASE_URL`을 확인하고 수정

### 모델을 찾을 수 없음
```
Error: model 'llama3' not found
```

**해결 방법:**
```bash
ollama pull llama3
ollama list  # 설치된 모델 확인
```

### 웹페이지를 가져올 수 없음
```
Error: 웹페이지를 가져올 수 없습니다
```

**해결 방법:**
1. 인터넷 연결 확인
2. URL이 올바른지 확인 (http:// 또는 https:// 포함)
3. `config.py`에서 `FETCH_TIMEOUT` 증가
4. 방화벽 또는 프록시 설정 확인

### JavaScript 렌더링이 필요한 사이트
일부 사이트는 JavaScript로 콘텐츠를 렌더링합니다.

**해결 방법:**
```bash
# Playwright 설치 (선택사항)
pip install -r requirements-optional.txt
playwright install chromium

# config.py에서 페처 타입 변경
FETCHER_TYPE = 'playwright'
```

## 📚 추가 문서

- **[README.md](README.md)**: 프로젝트 전체 개요 및 기능 소개
- **[ARCHITECTURE.md](ARCHITECTURE.md)**: 상세한 아키텍처 설계 문서
- **[PROJECT_SUMMARY.md](PROJECT_SUMMARY.md)**: 구현 완료 항목 및 향후 계획

## 💡 예제 URL

테스트해 볼 만한 URL들:

- **뉴스 기사**: `https://news.ycombinator.com/`
- **블로그 포스트**: `https://medium.com/`
- **기술 문서**: `https://python.org/`
- **Wikipedia**: `https://en.wikipedia.org/wiki/Artificial_intelligence`

## 🆘 도움이 필요하신가요?

1. **문서 확인**: `README.md`와 `ARCHITECTURE.md`를 읽어보세요
2. **테스트 실행**: `python test_connection.py`로 연결 상태 확인
3. **로그 확인**: `config.py`에서 `DEBUG = True` 설정

---

**즐거운 요약 되세요! 🎉**
