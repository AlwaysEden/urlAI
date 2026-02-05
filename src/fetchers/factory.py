"""
웹 페처 팩토리
"""
from typing import Dict, Type
from .base import WebFetcher
from .requests_fetcher import RequestsFetcher
from ..exceptions import ConfigError


class FetcherFactory:
    """웹 페처 생성 팩토리"""
    
    _fetchers: Dict[str, Type[WebFetcher]] = {
        'requests': RequestsFetcher,
        # 미래 확장:
        # 'playwright': PlaywrightFetcher,
        # 'mcp': MCPFetcher,
    }
    
    @classmethod
    def create(cls, fetcher_type: str = 'requests') -> WebFetcher:
        """
        지정된 타입의 페처 인스턴스를 생성합니다.
        
        Args:
            fetcher_type: 페처 타입 ('requests', 'playwright', 'mcp')
            
        Returns:
            WebFetcher 인스턴스
            
        Raises:
            ConfigError: 알 수 없는 페처 타입
        """
        if fetcher_type not in cls._fetchers:
            available = ', '.join(cls._fetchers.keys())
            raise ConfigError(
                f"알 수 없는 페처 타입: {fetcher_type}\n"
                f"사용 가능한 타입: {available}"
            )
        
        return cls._fetchers[fetcher_type]()
    
    @classmethod
    def register(cls, name: str, fetcher_class: Type[WebFetcher]) -> None:
        """
        새로운 페처 구현체를 등록합니다.
        
        Args:
            name: 페처 이름
            fetcher_class: WebFetcher 서브클래스
        """
        if not issubclass(fetcher_class, WebFetcher):
            raise ConfigError(f"{fetcher_class}는 WebFetcher를 상속해야 합니다.")
        
        cls._fetchers[name] = fetcher_class
    
    @classmethod
    def list_available(cls) -> list:
        """
        사용 가능한 페처 목록을 반환합니다.
        
        Returns:
            페처 이름 리스트
        """
        return list(cls._fetchers.keys())
