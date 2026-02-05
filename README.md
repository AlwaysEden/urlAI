# urlAI

URL을 입력하면 AI가 웹 페이지 내용을 구조화하여 요약해주는 서비스입니다.

## Features

- 🌐 **웹 크롤링** - URL에서 자동으로 본문 추출
- 🤖 **로컬 LLM** - Ollama 기반 프라이버시 보호
- 📊 **구조화된 요약** - 제목, 주요 내용, 결론으로 정리
- ⚡ **빠른 처리** - selectolax 기반 고속 HTML 파싱
- 🎨 **간단한 UI** - Streamlit 웹 인터페이스

## Quick Start

### Prerequisites

- Python 3.9+
- [Ollama](https://ollama.com/)

### Installation

```bash
# Clone repository
git clone https://github.com/your-username/urlAI.git
cd urlAI

# Install dependencies
pip install -r requirements.txt

# Start Ollama (in separate terminal)
ollama serve
ollama pull llama3

# Run application
streamlit run app.py
```

Open http://localhost:8501 in your browser.

## Usage

### Basic

1. Enter a URL in the input field
2. Click "요약하기" button
3. View the structured summary

### Configuration

Edit `config.py` to customize:

```python
# LLM model
OLLAMA_MODEL = 'llama3'  # or 'qwen2.5:7b', 'mistral'

# Web fetcher
FETCHER_TYPE = 'requests'  # or 'playwright' for JS-heavy sites

# Timeouts
FETCH_TIMEOUT = 30
OLLAMA_TIMEOUT = 60
```

### Docker

```bash
# Start Ollama on host
ollama serve

# Run with Docker Compose
docker-compose up -d
```

## Architecture

MSA 원칙을 적용한 모듈형 설계:

```
┌─────────────┐
│ Streamlit   │  UI Layer
└──────┬──────┘
       │
┌──────▼──────┐
│Orchestrator │  Workflow coordination
└──┬────┬────┬┘
   │    │    │
┌──▼─┐┌─▼──┐┌▼────┐
│Fetch││Proc││ LLM │  Business logic
└────┘└────┘└─────┘
```

### Design Patterns

- **Abstract Factory** - 교체 가능한 Fetcher/Summarizer
- **Dependency Injection** - 느슨한 결합
- **Strategy Pattern** - 런타임 구현체 교체

### Project Structure

```
src/
├── orchestrator.py         # Workflow coordination
├── content_processor.py    # Text extraction & cleaning
├── fetchers/
│   ├── base.py            # Abstract interface
│   ├── factory.py         # Factory pattern
│   └── requests_fetcher.py
└── summarizers/
    ├── base.py            # Abstract interface
    ├── factory.py
    └── ollama_summarizer.py
```

## Technical Highlights

### Fast HTML Parsing

selectolax를 사용하여 BeautifulSoup 대비 **5-10배 빠른** HTML 파싱:

```python
from selectolax.parser import HTMLParser

tree = HTMLParser(html_content)
for tag in tree.css('script, style'):
    tag.decompose()
```

### Accurate Content Extraction

trafilatura의 Readability 알고리즘으로 본문 추출:

```python
from trafilatura import extract

text = extract(
    html_content,
    include_comments=False,
    include_tables=True,
    favor_recall=False  # Precision over recall
)
```

### Model Context Optimization

모델별 컨텍스트 길이를 자동으로 인식하고 최적화:

```python
MODEL_CONTEXT_LIMITS = {
    "qwen2.5": 128000,   # 128K tokens
    "llama3.2": 128000,
    "mistral": 32000,
}

def get_model_context_limit(model_name: str) -> int:
    for prefix, limit in MODEL_CONTEXT_LIMITS.items():
        if prefix in model_name.lower():
            return int(limit * 0.85)  # Reserve for prompt
    return 8000  # Default
```

### Extensible Architecture

새로운 Fetcher/Summarizer 추가가 간단합니다:

```python
# 1. Implement interface
class MyFetcher(WebFetcher):
    def fetch(self, url: str) -> str:
        # Implementation
        pass

# 2. Register in factory
FetcherFactory.register('my_fetcher', MyFetcher)

# 3. Configure
FETCHER_TYPE = 'my_fetcher'
```

## Testing

```bash
# Connection test
python test_connection.py

# Fetcher test
python test_fetcher.py

# Summarizer test
python test_summarizer.py
```

## Tech Stack

| Category | Technology | Purpose |
|----------|-----------|---------|
| Language | Python 3.9+ | Core language |
| UI | Streamlit | Web interface |
| LLM | Ollama | Local LLM runtime |
| Framework | LangChain | LLM orchestration |
| Parsing | trafilatura | Content extraction |
| Parsing | selectolax | Fast HTML parsing |
| HTTP | requests | Web fetching |

## Advanced Usage

### JavaScript Rendering

일부 사이트는 JavaScript 렌더링이 필요합니다:

```bash
pip install -r requirements-optional.txt
playwright install chromium
```

```python
# config.py
FETCHER_TYPE = 'playwright'
```

### Different Models

```bash
# Download models
ollama pull qwen2.5:7b   # 128K context, good for reasoning
ollama pull mistral      # Fast, 32K context
ollama pull gemma2       # Lightweight

# List installed models
ollama list
```

```python
# config.py
OLLAMA_MODEL = 'qwen2.5:7b'
```

## Troubleshooting

### Ollama connection failed

```bash
# Check if Ollama is running
ps aux | grep ollama

# Restart Ollama
ollama serve

# Test connection
curl http://localhost:11434/api/version
```

### Model not found

```bash
ollama pull llama3
ollama list
```

### Slow performance

모델 크기와 하드웨어에 따라 성능이 달라집니다. GPU 사용을 권장합니다.

## License

MIT License - see [LICENSE](LICENSE) file for details.

## Acknowledgments

- [Ollama](https://ollama.com/) - Local LLM runtime
- [Streamlit](https://streamlit.io/) - Web framework
- [LangChain](https://langchain.com/) - LLM framework
- [trafilatura](https://github.com/adbar/trafilatura) - Content extraction
- [selectolax](https://github.com/rushter/selectolax) - HTML parser
