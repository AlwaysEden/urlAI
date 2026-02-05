"""
요약기 팩토리
"""
from typing import Dict, Type
from .base import Summarizer
from .ollama_summarizer import OllamaSummarizer
from ..exceptions import ConfigError


class SummarizerFactory:
    """요약기 생성 팩토리"""
    
    _summarizers: Dict[str, Type[Summarizer]] = {
        'ollama': OllamaSummarizer,
        # 미래 확장:
        # 'openai': OpenAISummarizer,
        # 'anthropic': AnthropicSummarizer,
    }
    
    @classmethod
    def create(cls, summarizer_type: str = 'ollama', **kwargs) -> Summarizer:
        """
        지정된 타입의 요약기 인스턴스를 생성합니다.
        
        Args:
            summarizer_type: 요약기 타입 ('ollama', 'openai')
            **kwargs: 요약기별 추가 인자
            
        Returns:
            Summarizer 인스턴스
            
        Raises:
            ConfigError: 알 수 없는 요약기 타입
        """
        if summarizer_type not in cls._summarizers:
            available = ', '.join(cls._summarizers.keys())
            raise ConfigError(
                f"알 수 없는 요약기 타입: {summarizer_type}\n"
                f"사용 가능한 타입: {available}"
            )
        
        return cls._summarizers[summarizer_type](**kwargs)
    
    @classmethod
    def register(cls, name: str, summarizer_class: Type[Summarizer]) -> None:
        """
        새로운 요약기 구현체를 등록합니다.
        
        Args:
            name: 요약기 이름
            summarizer_class: Summarizer 서브클래스
        """
        if not issubclass(summarizer_class, Summarizer):
            raise ConfigError(f"{summarizer_class}는 Summarizer를 상속해야 합니다.")
        
        cls._summarizers[name] = summarizer_class
    
    @classmethod
    def list_available(cls) -> list:
        """
        사용 가능한 요약기 목록을 반환합니다.
        
        Returns:
            요약기 이름 리스트
        """
        return list(cls._summarizers.keys())
