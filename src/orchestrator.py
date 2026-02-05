"""
URL 요약 워크플로우 오케스트레이터
"""
from typing import Dict, Any, Optional
from .fetchers.base import WebFetcher
from .summarizers.base import Summarizer
from .content_processor import ContentProcessor
from .exceptions import URLAIException, FetchError, ProcessError, SummarizeError


class URLSummarizerOrchestrator:
    """
    URL 요약 워크플로우를 조율하는 오케스트레이터
    
    의존성 주입(DI) 패턴을 사용하여 페처와 요약기를 교체 가능하게 설계되었습니다.
    """
    
    def __init__(self, fetcher: WebFetcher, summarizer: Summarizer):
        """
        오케스트레이터 초기화
        
        Args:
            fetcher: 웹 페처 구현체 (WebFetcher 인터페이스)
            summarizer: 요약기 구현체 (Summarizer 인터페이스)
        """
        self.fetcher = fetcher
        self.summarizer = summarizer
        self.processor = ContentProcessor()
    
    def process_url(
        self, 
        url: str, 
        fetch_timeout: int = 30,
        max_content_length: Optional[int] = None
    ) -> Dict[str, Any]:
        """
        URL을 처리하여 요약을 생성합니다.
        
        워크플로우:
        1. 웹 페처로 HTML 가져오기
        2. 콘텐츠 처리기로 텍스트 및 메타데이터 추출
        3. 텍스트 청킹 (필요 시)
        4. 요약기로 요약 생성
        
        Args:
            url: 처리할 URL
            fetch_timeout: 페치 타임아웃 (초)
            max_content_length: 최대 콘텐츠 길이 (문자 수). 
                               None이면 요약기의 모델별 최대 길이를 자동으로 사용합니다.
            
        Returns:
            처리 결과:
            {
                "url": str,
                "summary": {
                    "title": str,
                    "main_points": List[str],
                    "conclusion": str
                },
                "stats": {
                    "characters": int,
                    "words": int,
                    "sentences": int
                },
                "metadata": {
                    "title": str,
                    "author": str,
                    "date": str,
                    "url": str,
                    "description": str
                },
                "status": "success"
            }
            
        Raises:
            FetchError: 페이지 가져오기 실패
            ProcessError: 콘텐츠 처리 실패
            SummarizeError: 요약 생성 실패
        """
        result = {
            "url": url,
            "summary": None,
            "stats": None,
            "metadata": None,
            "status": "pending"
        }
        
        try:
            # 요약기로부터 최대 콘텐츠 길이 가져오기
            if max_content_length is None:
                if hasattr(self.summarizer, 'get_max_content_length'):
                    max_content_length = self.summarizer.get_max_content_length()
                else:
                    max_content_length = 8000  # 기본값
            
            # 1단계: HTML 가져오기
            html = self._fetch_html(url, fetch_timeout)
            
            # 2단계: 텍스트 및 메타데이터 추출
            extracted = self._extract_text_with_metadata(html)
            text = extracted["text"]
            result["metadata"] = extracted["metadata"]
            
            # 3단계: 텍스트 통계
            stats = self.processor.get_summary_stats(text)
            result["stats"] = stats
            
            # 4단계: 텍스트 청킹 (길이 제한)
            if len(text) > max_content_length:
                chunks = self.processor.chunk_text(text, max_length=max_content_length)
                # 첫 번째 청크만 사용 (향후 개선 가능)
                text = chunks[0]
            
            # 5단계: 요약 생성
            summary = self._generate_summary(text)
            result["summary"] = summary
            result["status"] = "success"
            
            return result
            
        except (FetchError, ProcessError, SummarizeError) as e:
            # 명시적으로 처리된 오류
            result["status"] = "error"
            result["error"] = {
                "type": type(e).__name__,
                "message": str(e)
            }
            raise
        
        except Exception as e:
            # 예상치 못한 오류
            result["status"] = "error"
            result["error"] = {
                "type": "UnexpectedError",
                "message": str(e)
            }
            raise URLAIException(f"예상치 못한 오류 발생: {str(e)}") from e
    
    def _fetch_html(self, url: str, timeout: int) -> str:
        """
        HTML 콘텐츠를 가져옵니다.
        
        Args:
            url: 가져올 URL
            timeout: 타임아웃 (초)
            
        Returns:
            HTML 문자열
            
        Raises:
            FetchError: 페이지 가져오기 실패
        """
        try:
            return self.fetcher.fetch(url, timeout=timeout)
        except FetchError:
            raise
        except Exception as e:
            raise FetchError(f"HTML 가져오기 실패: {str(e)}") from e
    
    def _extract_text(self, html: str) -> str:
        """
        HTML에서 텍스트를 추출합니다.
        
        Args:
            html: HTML 문자열
            
        Returns:
            추출된 텍스트
            
        Raises:
            ProcessError: 텍스트 추출 실패
        """
        try:
            return self.processor.extract_text(html)
        except ProcessError:
            raise
        except Exception as e:
            raise ProcessError(f"텍스트 추출 실패: {str(e)}") from e
    
    def _extract_text_with_metadata(self, html: str) -> Dict[str, Any]:
        """
        HTML에서 텍스트와 메타데이터를 함께 추출합니다.
        
        Args:
            html: HTML 문자열
            
        Returns:
            텍스트와 메타데이터를 포함한 딕셔너리
            
        Raises:
            ProcessError: 텍스트 추출 실패
        """
        try:
            return self.processor.extract_with_metadata(html)
        except ProcessError:
            raise
        except Exception as e:
            raise ProcessError(f"텍스트 및 메타데이터 추출 실패: {str(e)}") from e
    
    def _generate_summary(self, text: str) -> Dict[str, Any]:
        """
        텍스트를 요약합니다.
        
        Args:
            text: 요약할 텍스트
            
        Returns:
            요약 결과
            
        Raises:
            SummarizeError: 요약 생성 실패
        """
        try:
            return self.summarizer.summarize(text)
        except SummarizeError:
            raise
        except Exception as e:
            raise SummarizeError(f"요약 생성 실패: {str(e)}") from e
    
    def cleanup(self) -> None:
        """
        리소스를 정리합니다.
        
        페처의 cleanup 메서드를 호출하여 세션 등의 리소스를 정리합니다.
        """
        if self.fetcher:
            try:
                self.fetcher.cleanup()
            except Exception as e:
                # 정리 중 오류는 로깅만 하고 무시
                print(f"리소스 정리 중 오류: {str(e)}")
    
    def __enter__(self):
        """Context Manager 진입"""
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        """Context Manager 종료 시 리소스 정리"""
        self.cleanup()
        return False
    
    def validate_url(self, url: str) -> bool:
        """
        URL의 기본적인 유효성을 검증합니다.
        
        Args:
            url: 검증할 URL
            
        Returns:
            유효하면 True, 아니면 False
        """
        import re
        
        # 기본 URL 패턴
        url_pattern = re.compile(
            r'^https?://'  # http:// or https://
            r'(?:(?:[A-Z0-9](?:[A-Z0-9-]{0,61}[A-Z0-9])?\.)+[A-Z]{2,6}\.?|'  # domain
            r'localhost|'  # localhost
            r'\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3})'  # IP
            r'(?::\d+)?'  # optional port
            r'(?:/?|[/?]\S+)$', re.IGNORECASE)
        
        return bool(url_pattern.match(url))
