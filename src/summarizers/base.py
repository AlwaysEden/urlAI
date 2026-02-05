"""
요약기 추상 인터페이스
"""
from abc import ABC, abstractmethod
from typing import Dict, List, Any


class Summarizer(ABC):
    """텍스트 요약을 생성하는 추상 인터페이스"""
    
    @abstractmethod
    def summarize(self, content: str) -> Dict[str, Any]:
        """
        텍스트를 구조화된 형식으로 요약합니다.
        
        Args:
            content: 요약할 텍스트
            
        Returns:
            구조화된 요약:
            {
                "title": str,              # 주제를 한 문장으로
                "main_points": List[str],  # 핵심 포인트 3-5개
                "conclusion": str          # 전체 요약 2-3 문장
            }
            
        Raises:
            SummarizeError: 요약 생성 실패 시
        """
        pass
