"""
웹 페처 추상 인터페이스
"""
from abc import ABC, abstractmethod


class WebFetcher(ABC):
    """웹 페이지 콘텐츠를 가져오는 추상 인터페이스"""
    
    @abstractmethod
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
        pass
    
    @abstractmethod
    def cleanup(self) -> None:
        """리소스 정리"""
        pass
    
    def __enter__(self):
        """Context Manager 진입"""
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        """Context Manager 종료 시 리소스 정리"""
        self.cleanup()
        return False
