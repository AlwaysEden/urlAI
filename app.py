"""
URL 요약 서비스 Streamlit 애플리케이션
"""
import streamlit as st
import config
from src.fetchers.factory import FetcherFactory
from src.summarizers.factory import SummarizerFactory
from src.orchestrator import URLSummarizerOrchestrator
from src.exceptions import FetchError, ProcessError, SummarizeError, URLAIException


# 페이지 설정
st.set_page_config(
    page_title=config.PAGE_TITLE,
    page_icon=config.PAGE_ICON,
    layout=config.LAYOUT,
    initial_sidebar_state="collapsed"
)


def initialize_orchestrator():
    """
    오케스트레이터를 초기화합니다.
    
    Returns:
        URLSummarizerOrchestrator 인스턴스
    """
    try:
        # 페처 생성
        fetcher = FetcherFactory.create(config.FETCHER_TYPE)
        
        # 요약기 생성
        summarizer = SummarizerFactory.create(
            config.SUMMARIZER_TYPE,
            model=config.OLLAMA_MODEL,
            base_url=config.OLLAMA_BASE_URL
        )
        
        # 오케스트레이터 생성
        orchestrator = URLSummarizerOrchestrator(fetcher, summarizer)
        
        return orchestrator
        
    except Exception as e:
        st.error(f"초기화 실패: {str(e)}")
        st.stop()


def display_summary(result: dict):
    """
    요약 결과를 화면에 표시합니다.
    
    Args:
        result: 처리 결과 딕셔너리
    """
    summary = result.get("summary")
    stats = result.get("stats")
    
    if not summary:
        st.warning("요약 결과가 없습니다.")
        return
    
    # 제목
    st.markdown("## 📄 요약 결과")
    
    # 주제
    st.markdown("### 🎯 주제")
    st.info(summary.get("title", "N/A"))
    
    # 주요 내용
    st.markdown("### 📌 주요 내용")
    main_points = summary.get("main_points", [])
    if main_points:
        for i, point in enumerate(main_points, 1):
            st.markdown(f"{i}. {point}")
    else:
        st.write("주요 내용이 없습니다.")
    
    # 결론
    st.markdown("### 💡 결론")
    st.success(summary.get("conclusion", "N/A"))
    
    # 통계 정보
    if stats:
        st.markdown("---")
        st.markdown("### 📊 통계")
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.metric("문자 수", f"{stats.get('characters', 0):,}")
        with col2:
            st.metric("단어 수", f"{stats.get('words', 0):,}")
        with col3:
            st.metric("문장 수", stats.get('sentences', 0))
        with col4:
            st.metric("단락 수", stats.get('paragraphs', 0))


def display_error(error_type: str, error_message: str):
    """
    에러 메시지를 화면에 표시합니다.
    
    Args:
        error_type: 에러 타입
        error_message: 에러 메시지
    """
    st.error(f"❌ **{error_type}**")
    st.write(error_message)
    
    # 에러 타입별 해결 방법 제시
    if "FetchError" in error_type:
        with st.expander("💡 해결 방법"):
            st.markdown("""
            - URL이 올바른지 확인하세요
            - 네트워크 연결을 확인하세요
            - 타임아웃 시간을 늘려보세요 (설정에서 조정)
            - 웹사이트가 접근 가능한지 확인하세요
            """)
    
    elif "ProcessError" in error_type:
        with st.expander("💡 해결 방법"):
            st.markdown("""
            - JavaScript 렌더링이 필요한 페이지일 수 있습니다
            - Playwright 페처를 사용해보세요 (config.py에서 설정)
            - 페이지 구조가 복잡할 수 있습니다
            """)
    
    elif "SummarizeError" in error_type:
        with st.expander("💡 해결 방법"):
            st.markdown("""
            - Ollama 서버가 실행 중인지 확인하세요:
              ```bash
              ollama serve
              ```
            - 모델이 설치되어 있는지 확인하세요:
              ```bash
              ollama list
              ollama pull llama3
              ```
            - Ollama 서버 URL을 확인하세요 (`config.py`)
            """)


def main():
    """메인 애플리케이션"""
    
    # 헤더
    st.title(config.PAGE_TITLE)
    st.markdown(config.PAGE_DESCRIPTION)
    st.markdown("---")
    
    # 사이드바 설정
    with st.sidebar:
        st.header("⚙️ 설정")
        
        st.markdown(f"**웹 페처:** `{config.FETCHER_TYPE}`")
        st.markdown(f"**요약기:** `{config.SUMMARIZER_TYPE}`")
        st.markdown(f"**LLM 모델:** `{config.OLLAMA_MODEL}`")
        
        # 모델 컨텍스트 정보
        model_context = config.get_model_context_limit(config.OLLAMA_MODEL)
        model_chars = config.get_max_content_chars(config.OLLAMA_MODEL)
        st.markdown(f"**컨텍스트:** `{model_context:,}` 토큰")
        st.markdown(f"**최대 문자:** `{model_chars:,}` 자")
        
        st.markdown("---")
        
        st.markdown("### 📖 사용 방법")
        st.markdown("""
        1. URL을 입력하세요
        2. '요약하기' 버튼을 클릭하세요
        3. AI가 페이지를 분석하고 요약합니다
        """)
        
        st.markdown("---")
        
        st.markdown("### ℹ️ 정보")
        st.markdown("""
        - **페처**: 웹 페이지 크롤링
        - **프로세서**: HTML → 텍스트 추출
        - **요약기**: LLM 기반 요약 생성
        """)
    
    # URL 입력
    url = st.text_input(
        "🌐 URL을 입력하세요",
        placeholder="https://example.com",
        help="요약할 웹 페이지의 URL을 입력하세요"
    )
    
    # 고급 설정
    with st.expander("🔧 고급 설정"):
        col1, col2 = st.columns(2)
        
        with col1:
            fetch_timeout = st.number_input(
                "페치 타임아웃 (초)",
                min_value=5,
                max_value=120,
                value=config.FETCH_TIMEOUT,
                step=5
            )
        
        with col2:
            # 모델의 최대 컨텍스트 길이를 기본값으로 사용
            model_max_chars = config.get_max_content_chars(config.OLLAMA_MODEL)
            use_auto_limit = st.checkbox(
                "모델 최대 길이 자동 사용",
                value=True,
                help=f"현재 모델: {model_max_chars:,}자"
            )
            
            if not use_auto_limit:
                max_length = st.number_input(
                    "최대 콘텐츠 길이 (문자)",
                    min_value=1000,
                    max_value=200000,
                    value=min(config.MAX_CONTENT_LENGTH, model_max_chars),
                    step=1000,
                    help="None으로 설정하면 모델 최대치 사용"
                )
            else:
                max_length = None
                st.info(f"자동: {model_max_chars:,}자")
    
    # 요약하기 버튼
    if st.button("📝 요약하기", type="primary", use_container_width=True):
        if not url:
            st.warning("URL을 입력해주세요.")
            return
        
        # 오케스트레이터 초기화
        orchestrator = initialize_orchestrator()
        
        # URL 유효성 검증
        if not orchestrator.validate_url(url):
            st.error("올바른 URL 형식이 아닙니다. http:// 또는 https://로 시작하는 URL을 입력하세요.")
            return
        
        # 진행 상태 표시
        progress_text = st.empty()
        progress_bar = st.progress(0)
        
        try:
            # 1단계: HTML 가져오기
            progress_text.text("📥 웹 페이지를 가져오는 중...")
            progress_bar.progress(25)
            
            with st.spinner("HTML 콘텐츠를 다운로드하는 중..."):
                # 실제 처리는 orchestrator에서 수행
                pass
            
            # 2단계: 텍스트 추출
            progress_text.text("🔍 텍스트를 추출하는 중...")
            progress_bar.progress(50)
            
            # 3단계: 요약 생성
            progress_text.text("🤖 AI가 요약을 생성하는 중...")
            progress_bar.progress(75)
            
            # 전체 프로세스 실행
            result = orchestrator.process_url(
                url,
                fetch_timeout=fetch_timeout,
                max_content_length=max_length
            )
            
            # 완료
            progress_text.text("✅ 완료!")
            progress_bar.progress(100)
            
            # 결과 표시
            st.markdown("---")
            display_summary(result)
            
            # 원본 URL 표시
            st.markdown("---")
            st.markdown(f"**원본 URL:** [{url}]({url})")
            
        except FetchError as e:
            progress_text.empty()
            progress_bar.empty()
            display_error("FetchError", str(e))
        
        except ProcessError as e:
            progress_text.empty()
            progress_bar.empty()
            display_error("ProcessError", str(e))
        
        except SummarizeError as e:
            progress_text.empty()
            progress_bar.empty()
            display_error("SummarizeError", str(e))
        
        except URLAIException as e:
            progress_text.empty()
            progress_bar.empty()
            display_error("URLAIException", str(e))
        
        except Exception as e:
            progress_text.empty()
            progress_bar.empty()
            display_error("예상치 못한 오류", str(e))
        
        finally:
            # 리소스 정리
            orchestrator.cleanup()
    
    # 푸터
    st.markdown("---")
    st.markdown(
        "<div style='text-align: center; color: gray;'>"
        "Made with ❤️ using Streamlit, LangChain, and Ollama"
        "</div>",
        unsafe_allow_html=True
    )


if __name__ == "__main__":
    main()
