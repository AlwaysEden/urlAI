# 아키텍처 문서

## 개요

URL 요약 서비스는 MSA(Microservice Architecture) 원칙을 따라 설계된 모듈형 시스템입니다. 각 컴포넌트는 느슨하게 결합되어 있어 독립적으로 개발, 테스트, 교체가 가능합니다.

## 시스템 아키텍처

```
┌─────────────────────────────────────────────────────────────┐
│                      Streamlit UI (app.py)                  │
│                    사용자 인터페이스 레이어                     │
└──────────────────────────┬──────────────────────────────────┘
                           │
                           ▼
┌─────────────────────────────────────────────────────────────┐
│              Orchestrator (orchestrator.py)                 │
│                   워크플로우 조율 레이어                        │
│  • 의존성 주입 (DI) 패턴                                       │
│  • 에러 처리 및 리소스 관리                                     │
└──┬────────────────────┬─────────────────────┬───────────────┘
   │                    │                     │
   ▼                    ▼                     ▼
┌──────────┐    ┌──────────────┐    ┌─────────────┐
│  Fetcher │    │  Processor   │    │ Summarizer  │
│  웹 페처  │    │ 콘텐츠 처리기 │    │   요약기     │
└──────────┘    └──────────────┘    └─────────────┘
     │                  │                    │
     ▼                  ▼                    ▼
┌──────────┐    ┌──────────────┐    ┌─────────────┐
│ requests │    │  selectolax  │    │   Ollama    │
│   HTTP   │    │     HTML     │    │  LangChain  │
└──────────┘    └──────────────┘    └─────────────┘
```

## 핵심 설계 패턴

### 1. 추상 팩토리 패턴 (Abstract Factory)

각 컴포넌트는 추상 인터페이스와 팩토리를 통해 생성됩니다.

```python
# 인터페이스 정의
class WebFetcher(ABC):
    @abstractmethod
    def fetch(self, url: str) -> str:
        pass

# 구현체
class RequestsFetcher(WebFetcher):
    def fetch(self, url: str) -> str:
        # 실제 구현
        pass

# 팩토리
class FetcherFactory:
    @classmethod
    def create(cls, type: str) -> WebFetcher:
        return cls._fetchers[type]()
```

**장점:**
- 새로운 구현체 추가 시 기존 코드 수정 불필요
- 런타임에 구현체 교체 가능
- 테스트 시 Mock 객체 주입 용이

### 2. 의존성 주입 (Dependency Injection)

오케스트레이터는 구체적인 구현체가 아닌 인터페이스에만 의존합니다.

```python
class URLSummarizerOrchestrator:
    def __init__(self, fetcher: WebFetcher, summarizer: Summarizer):
        self.fetcher = fetcher  # 인터페이스만 알고 있음
        self.summarizer = summarizer
```

**장점:**
- 느슨한 결합 (Loose Coupling)
- 단위 테스트 용이
- 유연한 구성 변경

### 3. 전략 패턴 (Strategy Pattern)

페처와 요약기는 교체 가능한 전략으로 동작합니다.

```
Orchestrator
    ├── Strategy 1: RequestsFetcher
    ├── Strategy 2: PlaywrightFetcher (미래)
    └── Strategy 3: MCPFetcher (미래)
```

## 모듈 구조

### 1. UI 레이어 (`app.py`)

**역할:**
- 사용자 입력 받기
- 진행 상태 표시
- 결과 렌더링
- 에러 메시지 표시

**의존성:**
- `config`: 설정 읽기
- `orchestrator`: 워크플로우 실행

### 2. 오케스트레이션 레이어 (`src/orchestrator.py`)

**역할:**
- 전체 워크플로우 조율
- 단계별 실행 (fetch → process → summarize)
- 에러 처리 및 전파
- 리소스 관리

**의존성:**
- `fetchers.WebFetcher`: 페처 인터페이스
- `summarizers.Summarizer`: 요약기 인터페이스
- `ContentProcessor`: 콘텐츠 처리기

### 3. 페처 레이어 (`src/fetchers/`)

**구조:**
```
fetchers/
├── base.py           # WebFetcher 인터페이스
├── factory.py        # FetcherFactory
└── requests_fetcher.py  # 현재 구현체
```

**역할:**
- URL에서 HTML 가져오기
- HTTP 세션 관리
- 타임아웃 및 재시도 처리

**확장 가능:**
- PlaywrightFetcher: JavaScript 렌더링
- MCPFetcher: Chrome DevTools MCP

### 4. 처리 레이어 (`src/content_processor.py`)

**역할:**
- HTML → 텍스트 변환
- 불필요한 요소 제거 (script, nav, footer 등)
- 텍스트 정제 (공백, 줄바꿈)
- 청킹 (LLM 컨텍스트 크기 고려)

**기술:**
- trafilatura: 정확한 본문 추출
- selectolax: 빠른 HTML 파싱 (C 기반)

### 5. 요약 레이어 (`src/summarizers/`)

**구조:**
```
summarizers/
├── base.py              # Summarizer 인터페이스
├── factory.py           # SummarizerFactory
└── ollama_summarizer.py # 현재 구현체
```

**역할:**
- 텍스트 → 구조화된 요약
- LLM 프롬프트 관리
- 응답 파싱 및 검증

**확장 가능:**
- OpenAISummarizer: GPT-4 사용
- AnthropicSummarizer: Claude 사용

### 6. 예외 레이어 (`src/exceptions.py`)

**계층 구조:**
```
URLAIException (기본)
├── FetchError (페처)
├── ProcessError (프로세서)
├── SummarizeError (요약기)
└── ConfigError (설정)
```

**목적:**
- 명확한 에러 유형 구분
- 적절한 에러 핸들링
- 사용자 친화적인 메시지

## 데이터 흐름

1. **입력 단계**
   ```
   사용자 → Streamlit UI → URL 입력
   ```

2. **검증 단계**
   ```
   Orchestrator.validate_url(url)
   ```

3. **페치 단계**
   ```
   Fetcher.fetch(url) → HTML 문자열
   ```

4. **처리 단계**
   ```
   ContentProcessor.extract_text(html) → 정제된 텍스트
   ContentProcessor.chunk_text(text) → 청크 리스트
   ```

5. **요약 단계**
   ```
   Summarizer.summarize(text) → 구조화된 요약
   {
       "title": str,
       "main_points": List[str],
       "conclusion": str
   }
   ```

6. **출력 단계**
   ```
   Streamlit UI → 요약 결과 렌더링
   ```

## 확장 가이드

### 새로운 페처 추가

1. `src/fetchers/` 에 새 파일 생성
2. `WebFetcher` 인터페이스 구현
3. `FetcherFactory`에 등록
4. `config.py`에서 선택 가능

```python
# 1. 구현
class MyFetcher(WebFetcher):
    def fetch(self, url: str) -> str:
        # 구현
        pass

# 2. 등록
FetcherFactory.register('my_fetcher', MyFetcher)

# 3. 설정
FETCHER_TYPE = 'my_fetcher'
```

### 새로운 요약기 추가

1. `src/summarizers/` 에 새 파일 생성
2. `Summarizer` 인터페이스 구현
3. `SummarizerFactory`에 등록
4. `config.py`에서 선택 가능

동일한 패턴을 따릅니다.

## 성능 최적화

### 현재 구현

- **trafilatura**: 정확한 본문 추출 및 메타데이터 처리
- **selectolax**: BeautifulSoup보다 5-10배 빠른 HTML 파싱
- **requests.Session**: 연결 재사용
- **청킹**: 긴 텍스트 효율적 처리

### 미래 최적화

- **캐싱**: 동일 URL 재요약 방지
- **병렬 처리**: 여러 URL 동시 처리
- **스트리밍**: LLM 응답 스트리밍

## 보안 고려사항

- **URL 유효성 검증**: 올바른 URL 형식 확인
- **타임아웃 설정**: DoS 공격 방지
- **사용자 입력 검증**: 안전한 입력 처리
- **리소스 제한**: 메모리 및 CPU 사용량 제한

## 테스트 전략

### 연결 테스트 (`test_connection.py`)
- Ollama 서버 연결 확인
- 모델 응답 검증

### 페처 테스트 (`test_fetcher.py`)
- 웹 페이지 가져오기 테스트
- 다양한 URL 패턴 검증
- 에러 처리 확인

### 요약기 테스트 (`test_summarizer.py`)
- 요약 생성 테스트
- 구조화된 응답 검증
- LLM 통합 테스트

## 배포 고려사항

### 의존성
- **Python 3.9+**: 메인 런타임
- **Ollama 서버**: LLM 실행 환경
- **Node.js**: MCP 사용 시 필요 (선택사항)

### 환경 변수
- `OLLAMA_BASE_URL`: Ollama 서버 주소
- `FETCHER_TYPE`: 페처 타입 선택
- `SUMMARIZER_TYPE`: 요약기 타입 선택
- `DEBUG`: 디버그 모드 활성화
- `LOG_LEVEL`: 로그 레벨 설정

### 스케일링 (향후 지원)
- Streamlit Cloud 배포
- Docker 컨테이너화
- 로드 밸런싱 및 수평 확장
