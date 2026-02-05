"""
Ollama LangChain 기반 요약기 구현
"""
import json
import re
import requests
from typing import Dict, Any
from langchain_community.llms import Ollama
from langchain_core.prompts import PromptTemplate
from .base import Summarizer
from ..exceptions import SummarizeError


class OllamaSummarizer(Summarizer):
    """
    Ollama + LangChain 기반 요약기
    
    로컬 LLM을 사용하여 텍스트를 구조화된 형식으로 요약합니다.
    모델별 컨텍스트 길이를 자동으로 감지하고 적용합니다.
    """
    
    def __init__(self, model: str = "llama3", base_url: str = "http://localhost:11434"):
        """
        OllamaSummarizer 초기화
        
        Args:
            model: Ollama 모델 이름 또는 모델 ID (digest)
            base_url: Ollama 서버 URL
        """
        self.model_identifier = model  # 원본 식별자 (이름 또는 ID)
        self.model = self._resolve_model_name(model, base_url)  # 실제 모델 이름
        self.base_url = base_url
        self.llm = None
        self.prompt_template = None
        self.max_content_chars = None  # 모델의 최대 콘텐츠 문자 수
        self._initialize()
    
    def _resolve_model_name(self, model_identifier: str, base_url: str) -> str:
        """
        모델 식별자(이름 또는 ID)를 실제 모델 이름으로 변환합니다.
        
        Args:
            model_identifier: 모델 이름 또는 ID
            base_url: Ollama 서버 URL
            
        Returns:
            실제 모델 이름
        """
        # 이미 모델 이름 형식이면 그대로 사용
        if ':' in model_identifier or '/' in model_identifier:
            return model_identifier
        
        # ID로 모델 조회 시도
        try:
            url = f"{base_url}/api/tags"
            response = requests.get(url, timeout=5)
            response.raise_for_status()
            
            data = response.json()
            models = data.get('models', [])
            
            # ID로 모델 검색
            for model in models:
                model_name = model.get('name', '')
                model_digest = model.get('digest', '')[:12]
                
                # ID가 digest와 일치하면 모델 이름 반환
                if (model_identifier in model_digest or 
                    model_digest.startswith(model_identifier) or
                    model_identifier in model_name):
                    return model_name
            
            # 찾지 못하면 원래 식별자 반환 (모델 이름일 수 있음)
            return model_identifier
            
        except Exception:
            # 조회 실패 시 원래 식별자 사용
            return model_identifier
    
    def _initialize(self) -> None:
        """LLM 및 프롬프트 템플릿 초기화"""
        try:
            # 모델별 최대 콘텐츠 길이 계산
            from config import get_max_content_chars
            self.max_content_chars = get_max_content_chars(self.model)
            
            # Ollama LLM 초기화
            self.llm = Ollama(
                model=self.model,
                base_url=self.base_url,
                temperature=0.7,
            )
            
            # 프롬프트 템플릿 설정
            template = """다음 웹 페이지 내용을 구조화된 형식으로 요약해주세요.

내용:
{content}

다음 형식으로 JSON 형태로 응답해주세요:
{{
    "title": "페이지의 주제를 한 문장으로 요약",
    "main_points": [
        "핵심 내용1",
        "핵심 내용2",
        "핵심 내용3",
    ],
    "conclusion": "전체 내용을 2-3 문장으로 요약"
}}

주의사항:
- 반드시 위의 JSON 형식으로만 응답하세요.
- Main points의 핵심 내용은 최소 5문장으로 구성된 논리적인 문단으로 작성하세요.
- 객관적이고 명확하게 작성하세요.
- 한국어로 작성하세요."""

            self.prompt_template = PromptTemplate(
                input_variables=["content"],
                template=template
            )
            
        except Exception as e:
            raise SummarizeError(f"Ollama 초기화 실패: {str(e)}")
    
    def get_max_content_length(self) -> int:
        """
        이 요약기가 처리할 수 있는 최대 콘텐츠 길이를 반환합니다.
        
        Returns:
            최대 콘텐츠 길이 (문자 수)
        """
        return self.max_content_chars if self.max_content_chars else 8000
    
    def summarize(self, content: str) -> Dict[str, Any]:
        """
        텍스트를 구조화된 형식으로 요약합니다.
        
        Args:
            content: 요약할 텍스트
            
        Returns:
            구조화된 요약 딕셔너리
            
        Raises:
            SummarizeError: 요약 생성 실패 시
        """
        if not self.llm or not self.prompt_template:
            raise SummarizeError("요약기가 초기화되지 않았습니다.")
        
        if not content or not content.strip():
            raise SummarizeError("빈 콘텐츠는 요약할 수 없습니다.")
        
        try:
            # 모델의 최대 콘텐츠 길이에 맞춰 자르기
            max_chars = self.get_max_content_length()
            trimmed_content = content[:max_chars]
            
            # 프롬프트 생성
            prompt = self.prompt_template.format(content=trimmed_content)
            
            # LLM 호출
            response = self.llm.invoke(prompt)
            
            # 응답 파싱
            summary = self._parse_response(response)
            
            return summary
            
        except json.JSONDecodeError as e:
            raise SummarizeError(f"응답 파싱 실패: {str(e)}\n응답: {response[:200]}")
        
        except Exception as e:
            error_msg = str(e)
            if "connection" in error_msg.lower():
                raise SummarizeError(
                    f"Ollama 서버 연결 실패: {self.base_url}\n"
                    "Ollama 서버가 실행 중인지 확인해주세요. (ollama serve)"
                )
            elif "timeout" in error_msg.lower():
                raise SummarizeError("LLM 응답 타임아웃: 요청 시간이 너무 깁니다.")
            else:
                raise SummarizeError(f"요약 생성 실패: {error_msg}")
    
    def _parse_response(self, response: str) -> Dict[str, Any]:
        """
        LLM 응답을 파싱하여 구조화된 딕셔너리로 변환
        
        Args:
            response: LLM 응답 문자열
            
        Returns:
            파싱된 요약 딕셔너리
        """
        # JSON 블록 추출 (```json ... ``` 형태 처리)
        json_match = re.search(r'```json\s*(\{.*?\})\s*```', response, re.DOTALL)
        if json_match:
            json_str = json_match.group(1)
        else:
            # 일반 JSON 추출
            json_match = re.search(r'\{.*\}', response, re.DOTALL)
            if json_match:
                json_str = json_match.group(0)
            else:
                # JSON 형식이 아닌 경우 기본 구조로 변환
                return self._fallback_parse(response)
        
        try:
            summary = json.loads(json_str)
            
            # 필수 필드 검증
            required_fields = ['title', 'main_points', 'conclusion']
            for field in required_fields:
                if field not in summary:
                    return self._fallback_parse(response)
            
            # main_points가 리스트인지 확인
            if not isinstance(summary['main_points'], list):
                summary['main_points'] = [str(summary['main_points'])]
            
            return summary
            
        except json.JSONDecodeError:
            return self._fallback_parse(response)
    
    def _fallback_parse(self, response: str) -> Dict[str, Any]:
        """
        JSON 파싱 실패 시 대체 파싱 방법
        
        Args:
            response: LLM 응답 문자열
            
        Returns:
            기본 구조의 요약 딕셔너리
        """
        lines = [line.strip() for line in response.split('\n') if line.strip()]
        
        return {
            "title": "웹 페이지 요약",
            "main_points": lines[:5] if len(lines) > 1 else [response[:200]],
            "conclusion": lines[-1] if lines else response[:200]
        }
