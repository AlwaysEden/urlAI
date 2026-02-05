"""
urlAI 설정 파일

애플리케이션의 모든 설정을 중앙에서 관리합니다.
환경에 맞게 설정을 수정하세요.
"""

import os

# ============================================================================
# 웹 페처 설정
# ============================================================================

# 사용할 페처 타입 ('requests', 'playwright', 'mcp' 등)
FETCHER_TYPE = 'requests'

# HTTP 요청 타임아웃 (초)
FETCH_TIMEOUT = 30

# User-Agent 헤더
USER_AGENT = 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'


# ============================================================================
# 콘텐츠 처리 설정
# ============================================================================

# 최대 콘텐츠 길이 (토큰) - 기본값, 모델별로 자동 조정됨
MAX_CONTENT_LENGTH = 8000

# 청킹 오버랩 (문장 수)
CHUNK_OVERLAP = 2

# 문자(character)를 토큰(token)으로 변환하는 비율
# 한국어/영어 평균: 1 토큰 ≈ 1.5-2자
CHAR_TO_TOKEN_RATIO = 1.5

# 모델별 컨텍스트 길이 제한 (토큰 단위)
MODEL_CONTEXT_LIMITS = {
    # Qwen 시리즈
    "qwen2.5": 128000,      # Qwen 2.5 - 128K tokens
    "qwen2": 32000,         # Qwen 2 - 32K tokens
    "qwen": 8000,           # Qwen 1 - 8K tokens
    
    # Llama 시리즈
    "llama3.2": 128000,     # Llama 3.2 - 128K tokens
    "llama3.1": 128000,     # Llama 3.1 - 128K tokens
    "llama3": 8000,         # Llama 3 - 8K tokens
    "llama2": 4096,         # Llama 2 - 4K tokens
    
    # Mistral 시리즈
    "mistral": 32000,       # Mistral - 32K tokens
    "mixtral": 32000,       # Mixtral - 32K tokens
    
    # Gemma 시리즈
    "gemma2": 8000,         # Gemma 2 - 8K tokens
    "gemma": 8000,          # Gemma - 8K tokens
    
    # 기타 모델
    "phi": 4096,            # Phi - 4K tokens
    "yi": 4096,             # Yi - 4K tokens
}

# 프롬프트 오버헤드 비율 (실제 콘텐츠에 사용 가능한 비율)
# 프롬프트 템플릿과 시스템 메시지를 위한 여유 공간
PROMPT_OVERHEAD_RATIO = 0.85


# ============================================================================
# Trafilatura 콘텐츠 추출 설정
# ============================================================================

# 댓글 포함 여부
TRAFILATURA_INCLUDE_COMMENTS = False

# 표(table) 포함 여부 (뉴스 기사의 데이터 표 보존)
TRAFILATURA_INCLUDE_TABLES = True

# Recall 우선 여부 (False면 정밀도 우선으로 불필요한 내용 최소화)
TRAFILATURA_FAVOR_RECALL = False

# Fallback 허용 여부
TRAFILATURA_NO_FALLBACK = False


# ============================================================================
# LLM 요약기 설정
# ============================================================================

# 사용할 요약기 타입 ('ollama', 'openai', 'anthropic' 등)
SUMMARIZER_TYPE = 'ollama'

# Ollama 모델명 (또는 모델 ID/digest)
# 모델 이름 또는 'model_name@digest' 형식으로 지정 가능
# 예: 'llama3', 'qwen2.5:7b', 'mistral' 등
OLLAMA_MODEL = 'llama3'

# Ollama 서버 URL
# WSL 환경에서 Ollama를 로컬에 설치하여 사용
# 환경변수 OLLAMA_BASE_URL로 오버라이드 가능
OLLAMA_BASE_URL = os.getenv('OLLAMA_BASE_URL', 'http://localhost:11434')

# Ollama 요청 타임아웃 (초)
OLLAMA_TIMEOUT = 60


# ============================================================================
# Streamlit UI 설정
# ============================================================================

# 페이지 제목
PAGE_TITLE = "urlAI - 웹 콘텐츠 요약기"

# 페이지 아이콘
PAGE_ICON = "🤖"

# 페이지 설명
PAGE_DESCRIPTION = "URL을 입력하면 해당 페이지의 내용을 LLM이 구조화하여 요약해드립니다."

# 기본 레이아웃 ('centered' 또는 'wide')
LAYOUT = "centered"


# ============================================================================
# 로깅 설정
# ============================================================================

# 로그 레벨 ('DEBUG', 'INFO', 'WARNING', 'ERROR', 'CRITICAL')
LOG_LEVEL = os.getenv('LOG_LEVEL', 'INFO')


# ============================================================================
# 개발 모드 설정
# ============================================================================

# 디버그 모드 (개발 시 True, 운영 시 False)
DEBUG = os.getenv('DEBUG', 'False').lower() == 'true'

# 상세 에러 출력
VERBOSE_ERRORS = DEBUG


# ============================================================================
# 캐싱 설정 (미래 확장용)
# ============================================================================

# 캐시 활성화 여부
ENABLE_CACHE = False

# 캐시 만료 시간 (초)
CACHE_TTL = 3600


# ============================================================================
# 모델 컨텍스트 길이 유틸리티
# ============================================================================

def get_model_context_limit(model_name: str) -> int:
    """
    모델 이름으로부터 컨텍스트 길이 제한을 가져옵니다.
    
    Args:
        model_name: Ollama 모델 이름 또는 digest (예: "qwen2.5:7b", "llama3", "cbf0f5c06b09")
        
    Returns:
        해당 모델의 컨텍스트 길이 제한 (토큰 단위)
    """
    if not model_name:
        return MAX_CONTENT_LENGTH
    
    # 모델 이름을 소문자로 변환하고 버전 정보 추출
    model_lower = model_name.lower()
    
    # 모델별 컨텍스트 길이 확인
    for model_prefix, context_limit in MODEL_CONTEXT_LIMITS.items():
        if model_prefix in model_lower:
            return int(context_limit * PROMPT_OVERHEAD_RATIO)
    
    # 기본값 반환
    return MAX_CONTENT_LENGTH


def get_max_content_chars(model_name: str) -> int:
    """
    모델의 최대 콘텐츠 길이를 문자(character) 단위로 반환합니다.
    
    Args:
        model_name: Ollama 모델 이름 또는 digest
        
    Returns:
        최대 콘텐츠 길이 (문자 단위)
    """
    token_limit = get_model_context_limit(model_name)
    # 토큰을 문자로 변환
    return int(token_limit * CHAR_TO_TOKEN_RATIO)


# ============================================================================
# 설정 검증
# ============================================================================

def validate_config():
    """설정값의 유효성을 검증합니다."""
    errors = []
    
    # 페처 타입 검증
    valid_fetcher_types = ['requests', 'playwright', 'mcp']
    if FETCHER_TYPE not in valid_fetcher_types:
        errors.append(f"FETCHER_TYPE은 {valid_fetcher_types} 중 하나여야 합니다.")
    
    # 요약기 타입 검증
    valid_summarizer_types = ['ollama', 'openai', 'anthropic']
    if SUMMARIZER_TYPE not in valid_summarizer_types:
        errors.append(f"SUMMARIZER_TYPE은 {valid_summarizer_types} 중 하나여야 합니다.")
    
    # 타임아웃 검증
    if FETCH_TIMEOUT <= 0:
        errors.append("FETCH_TIMEOUT은 0보다 커야 합니다.")
    
    if OLLAMA_TIMEOUT <= 0:
        errors.append("OLLAMA_TIMEOUT은 0보다 커야 합니다.")
    
    # 최대 콘텐츠 길이 검증
    if MAX_CONTENT_LENGTH <= 0:
        errors.append("MAX_CONTENT_LENGTH는 0보다 커야 합니다.")
    
    if errors:
        error_msg = "\n".join([f"  - {e}" for e in errors])
        raise ValueError(f"설정 검증 실패:\n{error_msg}")


# ============================================================================
# 설정 정보 출력
# ============================================================================

def print_config():
    """현재 설정을 출력합니다."""
    print("=" * 60)
    print("urlAI 설정 정보")
    print("=" * 60)
    print(f"\n📋 페처 설정:")
    print(f"  - 타입: {FETCHER_TYPE}")
    print(f"  - 타임아웃: {FETCH_TIMEOUT}초")
    
    print(f"\n🤖 요약기 설정:")
    print(f"  - 타입: {SUMMARIZER_TYPE}")
    print(f"  - 모델: {OLLAMA_MODEL}")
    print(f"  - Ollama URL: {OLLAMA_BASE_URL}")
    
    print(f"\n📝 콘텐츠 설정:")
    print(f"  - 기본 최대 길이: {MAX_CONTENT_LENGTH} 토큰")
    print(f"  - 모델별 컨텍스트 길이: {get_model_context_limit(OLLAMA_MODEL):,} 토큰")
    print(f"  - 모델별 최대 문자 수: {get_max_content_chars(OLLAMA_MODEL):,} 자")
    print(f"  - 청킹 오버랩: {CHUNK_OVERLAP} 문장")
    print(f"  - 문자→토큰 비율: {CHAR_TO_TOKEN_RATIO}")
    
    print(f"\n🔍 Trafilatura 추출 설정:")
    print(f"  - 댓글 포함: {TRAFILATURA_INCLUDE_COMMENTS}")
    print(f"  - 표 포함: {TRAFILATURA_INCLUDE_TABLES}")
    print(f"  - Recall 우선: {TRAFILATURA_FAVOR_RECALL}")
    print(f"  - Fallback 비활성화: {TRAFILATURA_NO_FALLBACK}")
    
    print(f"\n🔧 기타 설정:")
    print(f"  - 디버그 모드: {DEBUG}")
    print(f"  - 로그 레벨: {LOG_LEVEL}")
    print("=" * 60)


# 모듈 로드 시 설정 검증
if __name__ != "__main__":
    try:
        validate_config()
    except ValueError as e:
        print(f"⚠️  경고: {e}")


# 직접 실행 시 설정 출력
if __name__ == "__main__":
    print_config()
    print("\n✅ 설정 검증 통과!")
