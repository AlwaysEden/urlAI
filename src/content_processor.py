"""
콘텐츠 추출 및 전처리 모듈
"""
import re
from typing import List, Dict, Any, Optional
from trafilatura import extract
from trafilatura.metadata import extract_metadata
from .exceptions import ProcessError

# config에서 설정 불러오기 (선택적)
try:
    from config import (
        TRAFILATURA_INCLUDE_COMMENTS,
        TRAFILATURA_INCLUDE_TABLES,
        TRAFILATURA_FAVOR_RECALL,
        TRAFILATURA_NO_FALLBACK
    )
except ImportError:
    # config 파일이 없거나 설정이 없는 경우 기본값 사용
    TRAFILATURA_INCLUDE_COMMENTS = False
    TRAFILATURA_INCLUDE_TABLES = True
    TRAFILATURA_FAVOR_RECALL = False
    TRAFILATURA_NO_FALLBACK = False


class ContentProcessor:
    """
    HTML에서 텍스트를 추출하고 전처리하는 클래스
    
    trafilatura를 사용하여 Readability 알고리즘 기반으로 본문을 추출하고,
    광고, 네비게이션 등 불필요한 요소를 자동으로 제거합니다.
    """
    
    def __init__(self):
        """ContentProcessor 초기화"""
        # trafilatura 추출 옵션 (config에서 불러오거나 기본값 사용)
        self.include_comments = TRAFILATURA_INCLUDE_COMMENTS
        self.include_tables = TRAFILATURA_INCLUDE_TABLES
        self.favor_recall = TRAFILATURA_FAVOR_RECALL
        self.no_fallback = TRAFILATURA_NO_FALLBACK
    
    def extract_text(self, html_content: str) -> str:
        """
        HTML에서 본문 텍스트를 추출합니다.
        
        trafilatura를 사용하여 Readability 알고리즘 기반으로
        본문만 깔끔하게 추출합니다.
        
        Args:
            html_content: HTML 문자열
            
        Returns:
            추출된 텍스트
            
        Raises:
            ProcessError: HTML 파싱 실패 시
        """
        if not html_content or not html_content.strip():
            raise ProcessError("빈 HTML 콘텐츠입니다.")
        
        try:
            # trafilatura로 본문 추출
            text = extract(
                html_content,
                include_comments=self.include_comments,
                include_tables=self.include_tables,
                favor_recall=self.favor_recall,
                no_fallback=self.no_fallback
            )
            
            if not text:
                raise ProcessError("추출된 텍스트가 없습니다. JavaScript 렌더링이 필요할 수 있습니다.")
            
            # 텍스트 정제
            cleaned_text = self._clean_text(text)
            
            return cleaned_text
            
        except Exception as e:
            if isinstance(e, ProcessError):
                raise
            raise ProcessError(f"HTML 파싱 실패: {str(e)}")
    
    def extract_with_metadata(self, html_content: str) -> Dict[str, Any]:
        """
        HTML에서 본문 텍스트와 메타데이터를 함께 추출합니다.
        
        Args:
            html_content: HTML 문자열
            
        Returns:
            텍스트와 메타데이터를 포함한 딕셔너리:
            {
                "text": str,
                "metadata": {
                    "title": str,
                    "author": str,
                    "date": str,
                    "url": str,
                    "description": str
                }
            }
            
        Raises:
            ProcessError: HTML 파싱 실패 시
        """
        if not html_content or not html_content.strip():
            raise ProcessError("빈 HTML 콘텐츠입니다.")
        
        try:
            # 본문 텍스트 추출
            text = self.extract_text(html_content)
            
            # 메타데이터 추출
            metadata_obj = extract_metadata(html_content)
            
            # 메타데이터 딕셔너리로 변환
            metadata = {
                "title": metadata_obj.title if metadata_obj and metadata_obj.title else None,
                "author": metadata_obj.author if metadata_obj and metadata_obj.author else None,
                "date": metadata_obj.date if metadata_obj and metadata_obj.date else None,
                "url": metadata_obj.url if metadata_obj and metadata_obj.url else None,
                "description": metadata_obj.description if metadata_obj and metadata_obj.description else None
            }
            
            return {
                "text": text,
                "metadata": metadata
            }
            
        except Exception as e:
            if isinstance(e, ProcessError):
                raise
            raise ProcessError(f"메타데이터 추출 실패: {str(e)}")
    
    def _clean_text(self, text: str) -> str:
        """
        텍스트를 정제합니다.
        
        Args:
            text: 원본 텍스트
            
        Returns:
            정제된 텍스트
        """
        # 연속된 공백을 하나로
        text = re.sub(r'\s+', ' ', text)
        
        # 연속된 줄바꿈을 최대 2개로
        text = re.sub(r'\n{3,}', '\n\n', text)
        
        # 앞뒤 공백 제거
        text = text.strip()
        
        return text
    
    def chunk_text(self, text: str, max_length: int = 4000, overlap: int = 200) -> List[str]:
        """
        긴 텍스트를 청크로 분할합니다.
        
        Args:
            text: 분할할 텍스트
            max_length: 청크당 최대 길이 (문자 수)
            overlap: 청크 간 겹치는 부분 (문자 수)
            
        Returns:
            텍스트 청크 리스트
        """
        if len(text) <= max_length:
            return [text]
        
        chunks = []
        
        # 문장 단위로 분리 시도
        sentences = self._split_into_sentences(text)
        
        current_chunk = ""
        
        for sentence in sentences:
            # 현재 청크에 문장을 추가했을 때 길이 확인
            if len(current_chunk) + len(sentence) <= max_length:
                current_chunk += sentence + " "
            else:
                # 현재 청크 저장
                if current_chunk:
                    chunks.append(current_chunk.strip())
                
                # 새 청크 시작 (오버랩 고려)
                if chunks and overlap > 0:
                    # 이전 청크의 마지막 부분을 가져옴
                    prev_chunk = chunks[-1]
                    if len(prev_chunk) > overlap:
                        current_chunk = prev_chunk[-overlap:] + " " + sentence + " "
                    else:
                        current_chunk = sentence + " "
                else:
                    current_chunk = sentence + " "
        
        # 마지막 청크 추가
        if current_chunk:
            chunks.append(current_chunk.strip())
        
        return chunks if chunks else [text[:max_length]]
    
    def _split_into_sentences(self, text: str) -> List[str]:
        """
        텍스트를 문장 단위로 분리합니다.
        
        Args:
            text: 원본 텍스트
            
        Returns:
            문장 리스트
        """
        # 한국어와 영어 문장 구분 패턴
        # 마침표, 물음표, 느낌표 뒤에 공백이나 줄바꿈이 오는 경우
        pattern = r'(?<=[.!?])\s+(?=[A-Z가-힣])'
        sentences = re.split(pattern, text)
        
        # 빈 문장 제거
        sentences = [s.strip() for s in sentences if s.strip()]
        
        return sentences
    
    def get_summary_stats(self, text: str) -> dict:
        """
        텍스트 통계 정보를 반환합니다.
        
        Args:
            text: 분석할 텍스트
            
        Returns:
            통계 정보 딕셔너리
        """
        sentences = self._split_into_sentences(text)
        words = text.split()
        
        return {
            'characters': len(text),
            'words': len(words),
            'sentences': len(sentences),
            'paragraphs': text.count('\n\n') + 1
        }
