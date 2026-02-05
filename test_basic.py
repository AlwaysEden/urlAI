"""
기본 기능 테스트 스크립트
"""
import sys
from src.fetchers.factory import FetcherFactory
from src.summarizers.factory import SummarizerFactory
from src.orchestrator import URLSummarizerOrchestrator
from src.content_processor import ContentProcessor
from src.exceptions import FetchError, ProcessError, SummarizeError


def test_fetcher():
    """웹 페처 테스트"""
    print("=" * 60)
    print("웹 페처 테스트")
    print("=" * 60)
    
    try:
        fetcher = FetcherFactory.create('requests')
        print(f"✓ 페처 생성 성공: {type(fetcher).__name__}")
        
        # 간단한 페이지 테스트
        test_url = "https://example.com"
        print(f"\n테스트 URL: {test_url}")
        
        html = fetcher.fetch(test_url, timeout=10)
        print(f"✓ HTML 가져오기 성공: {len(html)} 문자")
        
        fetcher.cleanup()
        print("✓ 리소스 정리 완료")
        
        return True
        
    except FetchError as e:
        print(f"✗ FetchError: {e}")
        return False
    except Exception as e:
        print(f"✗ 예외 발생: {e}")
        return False


def test_content_processor():
    """콘텐츠 처리기 테스트"""
    print("\n" + "=" * 60)
    print("콘텐츠 처리기 테스트")
    print("=" * 60)
    
    try:
        processor = ContentProcessor()
        print(f"✓ 프로세서 생성 성공")
        
        # 샘플 HTML
        sample_html = """
        <html>
            <head><title>테스트 페이지</title></head>
            <body>
                <nav>내비게이션</nav>
                <h1>메인 제목</h1>
                <p>이것은 본문 텍스트입니다.</p>
                <p>두 번째 단락입니다.</p>
                <script>console.log('제거될 스크립트')</script>
                <footer>푸터</footer>
            </body>
        </html>
        """
        
        text = processor.extract_text(sample_html)
        print(f"✓ 텍스트 추출 성공: {len(text)} 문자")
        print(f"  추출된 텍스트: {text[:100]}...")
        
        stats = processor.get_summary_stats(text)
        print(f"✓ 통계 생성 성공: {stats}")
        
        # 청킹 테스트
        long_text = "테스트 문장입니다. " * 500
        chunks = processor.chunk_text(long_text, max_length=1000)
        print(f"✓ 청킹 성공: {len(chunks)} 개 청크")
        
        return True
        
    except ProcessError as e:
        print(f"✗ ProcessError: {e}")
        return False
    except Exception as e:
        print(f"✗ 예외 발생: {e}")
        return False


def test_summarizer():
    """요약기 테스트"""
    print("\n" + "=" * 60)
    print("요약기 테스트")
    print("=" * 60)
    
    try:
        summarizer = SummarizerFactory.create('ollama', model='llama3')
        print(f"✓ 요약기 생성 성공: {type(summarizer).__name__}")
        
        # 간단한 텍스트 요약
        sample_text = """
        인공지능(AI)은 컴퓨터 시스템이 인간의 지능을 모방하는 기술입니다.
        머신러닝과 딥러닝은 AI의 주요 기술입니다.
        최근 ChatGPT와 같은 대규모 언어 모델이 큰 주목을 받고 있습니다.
        AI는 의료, 금융, 교육 등 다양한 분야에서 활용되고 있습니다.
        """
        
        print("\n요약 생성 중... (시간이 걸릴 수 있습니다)")
        summary = summarizer.summarize(sample_text)
        
        print("✓ 요약 생성 성공")
        print(f"  제목: {summary.get('title')}")
        print(f"  주요 내용: {len(summary.get('main_points', []))}개")
        print(f"  결론: {summary.get('conclusion')[:50]}...")
        
        return True
        
    except SummarizeError as e:
        print(f"✗ SummarizeError: {e}")
        print("\n※ Ollama 서버가 실행 중인지 확인하세요:")
        print("   ollama serve")
        print("   ollama pull llama3")
        return False
    except Exception as e:
        print(f"✗ 예외 발생: {e}")
        return False


def test_orchestrator():
    """오케스트레이터 통합 테스트"""
    print("\n" + "=" * 60)
    print("오케스트레이터 통합 테스트")
    print("=" * 60)
    
    try:
        # 컴포넌트 생성
        fetcher = FetcherFactory.create('requests')
        summarizer = SummarizerFactory.create('ollama', model='llama3')
        orchestrator = URLSummarizerOrchestrator(fetcher, summarizer)
        
        print(f"✓ 오케스트레이터 생성 성공")
        
        # URL 유효성 검증 테스트
        valid_url = "https://example.com"
        invalid_url = "not-a-url"
        
        assert orchestrator.validate_url(valid_url) == True
        assert orchestrator.validate_url(invalid_url) == False
        print(f"✓ URL 유효성 검증 성공")
        
        # 전체 프로세스 테스트 (간단한 페이지)
        print(f"\n전체 프로세스 테스트: {valid_url}")
        print("처리 중... (시간이 걸릴 수 있습니다)")
        
        result = orchestrator.process_url(valid_url, fetch_timeout=15)
        
        print("✓ 전체 프로세스 성공")
        print(f"  상태: {result.get('status')}")
        print(f"  URL: {result.get('url')}")
        
        if result.get('summary'):
            summary = result['summary']
            print(f"  제목: {summary.get('title')}")
            print(f"  주요 내용: {len(summary.get('main_points', []))}개")
        
        if result.get('stats'):
            stats = result['stats']
            print(f"  통계: {stats.get('characters')} 문자, {stats.get('words')} 단어")
        
        orchestrator.cleanup()
        print("✓ 리소스 정리 완료")
        
        return True
        
    except Exception as e:
        print(f"✗ 예외 발생: {e}")
        return False


def main():
    """메인 테스트 함수"""
    print("\n" + "=" * 60)
    print("URL 요약 서비스 기본 테스트")
    print("=" * 60 + "\n")
    
    results = {
        "웹 페처": test_fetcher(),
        "콘텐츠 처리기": test_content_processor(),
        "요약기": test_summarizer(),
        "오케스트레이터": test_orchestrator(),
    }
    
    # 결과 요약
    print("\n" + "=" * 60)
    print("테스트 결과 요약")
    print("=" * 60)
    
    for name, result in results.items():
        status = "✓ 성공" if result else "✗ 실패"
        print(f"{name}: {status}")
    
    total = len(results)
    passed = sum(results.values())
    
    print(f"\n총 {total}개 테스트 중 {passed}개 성공")
    
    if passed == total:
        print("\n🎉 모든 테스트가 통과했습니다!")
        return 0
    else:
        print(f"\n⚠️ {total - passed}개 테스트가 실패했습니다.")
        return 1


if __name__ == "__main__":
    sys.exit(main())
