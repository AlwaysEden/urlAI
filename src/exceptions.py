"""
커스텀 예외 정의
"""


class URLAIException(Exception):
    """기본 예외 클래스"""
    pass


class FetchError(URLAIException):
    """웹 페이지 가져오기 관련 오류"""
    pass


class ProcessError(URLAIException):
    """콘텐츠 처리 관련 오류"""
    pass


class SummarizeError(URLAIException):
    """요약 생성 관련 오류"""
    pass


class ConfigError(URLAIException):
    """설정 관련 오류"""
    pass
