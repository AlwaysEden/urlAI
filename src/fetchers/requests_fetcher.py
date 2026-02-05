"""
Requests 기반 웹 페처 구현
"""
import requests
from typing import Optional
from .base import WebFetcher
from ..exceptions import FetchError


class RequestsFetcher(WebFetcher):
    """
    Requests 라이브러리 기반 웹 페처
    
    정적 HTML 페이지에 적합하며, JavaScript 렌더링은 지원하지 않습니다.
    """
    
    def __init__(self):
        """RequestsFetcher 초기화"""
        self.session: Optional[requests.Session] = None
        self._initialize_session()
    
    def _initialize_session(self) -> None:
        """HTTP 세션 초기화"""
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (compatible; URLSummarizer/1.0)',
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8',
            'Accept-Language': 'ko-KR,ko;q=0.9,en;q=0.8',
        })
    
    def fetch(self, url: str, timeout: int = 30) -> str:
        """
        URL에서 HTML 콘텐츠를 가져옵니다.
        
        Args:
            url: 가져올 URL
            timeout: 타임아웃 (초)
            
        Returns:
            HTML 문자열
            
        Raises:
            FetchError: 페이지 가져오기 실패 시
        """
        if not self.session:
            raise FetchError("세션이 초기화되지 않았습니다.")
        
        try:
            response = self.session.get(url, timeout=timeout)
            response.raise_for_status()
            
            # 인코딩 설정
            if response.encoding is None:
                response.encoding = 'utf-8'
            
            return response.text
            
        except requests.exceptions.Timeout:
            raise FetchError(f"타임아웃: {timeout}초 내에 응답이 없습니다. 타임아웃 시간을 늘려보세요.")
        
        except requests.exceptions.HTTPError as e:
            status_code = e.response.status_code
            if status_code == 404:
                raise FetchError(f"페이지를 찾을 수 없습니다 (404): {url}")
            elif status_code >= 500:
                raise FetchError(f"서버 오류 ({status_code}): 나중에 다시 시도해주세요.")
            else:
                raise FetchError(f"HTTP 오류 ({status_code}): {str(e)}")
        
        except requests.exceptions.ConnectionError:
            raise FetchError(f"연결 실패: 네트워크 연결을 확인하거나 URL이 올바른지 확인해주세요.")
        
        except requests.exceptions.RequestException as e:
            raise FetchError(f"요청 실패: {str(e)}")
        
        except Exception as e:
            raise FetchError(f"예상치 못한 오류: {str(e)}")
    
    def cleanup(self) -> None:
        """리소스 정리"""
        if self.session:
            self.session.close()
            self.session = None
