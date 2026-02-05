"""
다양한 URL 패턴 테스트
"""
import sys
import config
from src.fetchers.factory import FetcherFactory
from src.summarizers.factory import SummarizerFactory
from src.orchestrator import URLSummarizerOrchestrator


# 테스트할 URL 목록
TEST_URLS = [
    {
        "name": "Simple HTML",
        "url": "https://example.com",
        "description": "간단한 정적 HTML 페이지"
    },
    {
        "name": "Wikipedia (Korean)",
        "url": "https://ko.wikipedia.org/wiki/%EC%9D%B8%EA%B3%B5%EC%A7%80%EB%8A%A5",
        "description": "한국어 위키피디아 - 인공지능"
    },
    {
        "name": "News Article",
        "url": "https://www.bbc.com/news",
        "description": "BBC 뉴스 메인 페이지"
    },
]


def test_url(orchestrator, url_info):
    """
    단일 URL 테스트
    
    Args:
        orchestrator: URLSummarizerOrchestrator 인스턴스
        url_info: URL 정보 딕셔너리
    
    Returns:
        성공 여부 (bool)
    """
    name = url_info["name"]
    url = url_info["url"]
    description = url_info["description"]
    
    print(f"\n{'=' * 60}")
    print(f"테스트: {name}")
    print(f"URL: {url}")
    print(f"설명: {description}")
    print(f"{'=' * 60}")
    
    try:
        print("처리 중...")
        result = orchestrator.process_url(
            url, 
            fetch_timeout=config.FETCH_TIMEOUT,
            max_content_length=config.MAX_CONTENT_LENGTH
        )
        
        if result['status'] == 'success':
            print("✓ 성공")
            
            summary = result.get('summary', {})
            stats = result.get('stats', {})
            
            print(f"\n제목: {summary.get('title', 'N/A')}")
            
            print(f"\n주요 내용:")
            for i, point in enumerate(summary.get('main_points', []), 1):
                print(f"  {i}. {point[:80]}...")
            
            print(f"\n결론: {summary.get('conclusion', 'N/A')[:100]}...")
            
            print(f"\n통계:")
            print(f"  - 문자: {stats.get('characters', 0):,}")
            print(f"  - 단어: {stats.get('words', 0):,}")
            print(f"  - 문장: {stats.get('sentences', 0)}")
            
            return True
        else:
            print("✗ 실패")
            error = result.get('error', {})
            print(f"오류 타입: {error.get('type')}")
            print(f"오류 메시지: {error.get('message')}")
            return False
            
    except Exception as e:
        print(f"✗ 예외 발생: {str(e)}")
        return False


def main():
    """메인 테스트 함수"""
    print("=" * 60)
    print("URL 패턴 테스트")
    print("=" * 60)
    
    # 오케스트레이터 초기화
    try:
        fetcher = FetcherFactory.create(config.FETCHER_TYPE)
        summarizer = SummarizerFactory.create(
            config.SUMMARIZER_TYPE,
            model=config.OLLAMA_MODEL,
            base_url=config.OLLAMA_BASE_URL
        )
        orchestrator = URLSummarizerOrchestrator(fetcher, summarizer)
        print("\n✓ 오케스트레이터 초기화 성공")
        
    except Exception as e:
        print(f"\n✗ 초기화 실패: {e}")
        return 1
    
    # 각 URL 테스트
    results = []
    for url_info in TEST_URLS:
        result = test_url(orchestrator, url_info)
        results.append((url_info["name"], result))
    
    # 리소스 정리
    orchestrator.cleanup()
    
    # 결과 요약
    print(f"\n{'=' * 60}")
    print("테스트 결과 요약")
    print(f"{'=' * 60}")
    
    for name, result in results:
        status = "✓ 성공" if result else "✗ 실패"
        print(f"{name}: {status}")
    
    total = len(results)
    passed = sum(1 for _, r in results if r)
    
    print(f"\n총 {total}개 URL 테스트 중 {passed}개 성공")
    
    if passed == total:
        print("\n🎉 모든 URL 테스트가 통과했습니다!")
        return 0
    else:
        print(f"\n⚠️ {total - passed}개 URL 테스트가 실패했습니다.")
        return 1


if __name__ == "__main__":
    sys.exit(main())
