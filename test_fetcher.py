"""
Fetcher 결과물 테스트 스크립트

웹 페처의 결과물(HTML)과 후속 처리 결과를 확인하는 테스트입니다.
- 1단계: HTML 가져오기 (Fetcher)
- 2단계: 텍스트 추출 및 정제 (ContentProcessor)
- 4단계: 텍스트 청킹 (ContentProcessor)
"""
import sys
import os
from datetime import datetime
from src.fetchers.factory import FetcherFactory
from src.content_processor import ContentProcessor
from src.exceptions import FetchError, ProcessError


def test_fetcher_output():
    """Fetcher의 HTML 결과물과 후속 처리 결과를 테스트합니다."""
    print("=" * 80)
    print("Fetcher 및 ContentProcessor 전체 워크플로우 테스트")
    print("=" * 80)
    
    # 결과 저장 디렉토리 생성
    output_dir = "test_results"
    if not os.path.exists(output_dir):
        os.makedirs(output_dir)
        print(f"✓ 결과 저장 디렉토리 생성: {output_dir}/")
    else:
        print(f"✓ 결과 저장 디렉토리 사용: {output_dir}/")
    
    # 타임스탬프
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    
    # 테스트할 URL 목록
    test_urls = [
        {
            "url": "https://www.salesforce.com/kr/blog/generative-ai-prompts/",
            "description": "AI 프롬프트 생성가이드"
        },
        {
            "url": "https://n.news.naver.com/article/021/0002768865?cds=news_media_pc&type=editn",
            "description": "포스코 휴머노이드 로봇 도입 뉴스"
        },
        {
            "url": "https://blog.naver.com/success_young/223326472060",
            "description": "블로그"
        }
    ]
    
    try:
        # Fetcher와 ContentProcessor 생성
        fetcher = FetcherFactory.create('requests')
        processor = ContentProcessor()
        print(f"✓ Fetcher 생성 성공: {type(fetcher).__name__}")
        print(f"✓ ContentProcessor 생성 성공\n")
        
        results = []
        
        for idx, test_case in enumerate(test_urls, 1):
            url = test_case["url"]
            description = test_case["description"]
            
            print(f"\n[테스트 {idx}/{len(test_urls)}] {description}")
            print(f"URL: {url}")
            print("-" * 80)
            
            try:
                # ===== 1단계: HTML 가져오기 =====
                print(f"\n{'[1단계] HTML 가져오기':=^80}")
                html = fetcher.fetch(url, timeout=15)
                
                # 결과 분석
                html_length = len(html)
                html_lines = html.count('\n')
                has_html_tag = '<html' in html.lower()
                has_body_tag = '<body' in html.lower()
                has_head_tag = '<head' in html.lower()
                
                # 결과 출력
                print(f"\n✓ HTML 가져오기 성공!")
                print(f"  - 전체 길이: {html_length:,} 문자")
                print(f"  - 줄 수: {html_lines:,} 줄")
                print(f"  - HTML 구조:")
                print(f"    • <html> 태그: {'있음' if has_html_tag else '없음'}")
                print(f"    • <head> 태그: {'있음' if has_head_tag else '없음'}")
                print(f"    • <body> 태그: {'있음' if has_body_tag else '없음'}")
                
                # HTML 미리보기 (처음 500자)
                preview_length = 500
                preview = html[:preview_length]
                
                print(f"\n  - HTML 미리보기 (처음 {preview_length}자):")
                print("    " + "-" * 70)
                for line in preview.split('\n')[:10]:  # 최대 10줄만 표시
                    print(f"    {line[:74]}")
                if html_length > preview_length:
                    print(f"    ... (총 {html_length:,}자 중 {preview_length}자만 표시)")
                print("    " + "-" * 70)
                
                # ===== 2단계: 텍스트 추출 및 정제 =====
                print(f"\n{'[2단계] 텍스트 및 메타데이터 추출':=^80}")
                
                try:
                    # 텍스트와 메타데이터 함께 추출
                    extracted = processor.extract_with_metadata(html)
                    text = extracted["text"]
                    metadata = extracted["metadata"]
                    
                    text_length = len(text)
                    text_lines = text.count('\n')
                    
                    print(f"\n✓ 텍스트 추출 성공!")
                    print(f"  - 추출된 텍스트 길이: {text_length:,} 문자")
                    print(f"  - 줄 수: {text_lines:,} 줄")
                    print(f"  - HTML 대비 크기: {(text_length / html_length * 100):.1f}%")
                    
                    # 메타데이터 출력
                    print(f"\n  - 추출된 메타데이터:")
                    print(f"    • 제목: {metadata.get('title') or '(없음)'}")
                    print(f"    • 저자: {metadata.get('author') or '(없음)'}")
                    print(f"    • 날짜: {metadata.get('date') or '(없음)'}")
                    print(f"    • URL: {metadata.get('url') or '(없음)'}")
                    print(f"    • 설명: {metadata.get('description') or '(없음)'}")
                    
                    # 텍스트 통계
                    stats = processor.get_summary_stats(text)
                    print(f"\n  - 텍스트 통계:")
                    print(f"    • 문자 수: {stats['characters']:,}")
                    print(f"    • 단어 수: {stats['words']:,}")
                    print(f"    • 문장 수: {stats['sentences']:,}")
                    print(f"    • 문단 수: {stats['paragraphs']:,}")
                    
                    # 텍스트 미리보기
                    text_preview_length = 800
                    text_preview = text[:text_preview_length]
                    
                    print(f"\n  - 추출된 텍스트 미리보기 (처음 {text_preview_length}자):")
                    print("    " + "-" * 70)
                    for line in text_preview.split('\n')[:15]:
                        if line.strip():
                            print(f"    {line[:74]}")
                    if text_length > text_preview_length:
                        print(f"    ... (총 {text_length:,}자 중 {text_preview_length}자만 표시)")
                    print("    " + "-" * 70)
                    
                    # 텍스트 전체를 파일로 저장
                    safe_filename = url.replace("https://", "").replace("http://", "").replace("/", "_").replace(":", "_")
                    text_filename = f"{output_dir}/text_{timestamp}_{safe_filename}.txt"
                    
                    with open(text_filename, 'w', encoding='utf-8') as f:
                        f.write(f"URL: {url}\n")
                        f.write(f"설명: {description}\n")
                        f.write(f"추출 시간: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
                        f.write(f"=" * 80 + "\n\n")
                        f.write(f"메타데이터:\n")
                        f.write(f"  - 제목: {metadata.get('title') or '(없음)'}\n")
                        f.write(f"  - 저자: {metadata.get('author') or '(없음)'}\n")
                        f.write(f"  - 날짜: {metadata.get('date') or '(없음)'}\n")
                        f.write(f"  - URL: {metadata.get('url') or '(없음)'}\n")
                        f.write(f"  - 설명: {metadata.get('description') or '(없음)'}\n")
                        f.write(f"\n텍스트 통계:\n")
                        f.write(f"  - 문자 수: {stats['characters']:,}\n")
                        f.write(f"  - 단어 수: {stats['words']:,}\n")
                        f.write(f"  - 문장 수: {stats['sentences']:,}\n")
                        f.write(f"  - 문단 수: {stats['paragraphs']:,}\n")
                        f.write(f"\n" + "=" * 80 + "\n")
                        f.write(f"추출된 텍스트 전체:\n")
                        f.write(f"=" * 80 + "\n\n")
                        f.write(text)
                    
                    print(f"\n  💾 추출된 텍스트 전체 저장 완료:")
                    print(f"     {text_filename}")
                    
                    # ===== 4단계: 텍스트 청킹 =====
                    print(f"\n{'[4단계] 텍스트 청킹':=^80}")
                    
                    # 모델의 최대 컨텍스트 길이 사용
                    from config import get_max_content_chars, OLLAMA_MODEL
                    max_content_length = get_max_content_chars(OLLAMA_MODEL)
                    
                    if len(text) > max_content_length:
                        print(f"\n⚠️ 텍스트가 {max_content_length:,}자를 초과하여 청킹이 필요합니다.")
                        
                        chunks = processor.chunk_text(text, max_length=max_content_length)
                        
                        print(f"\n✓ 텍스트 청킹 완료!")
                        print(f"  - 생성된 청크 수: {len(chunks)}")
                        print(f"  - 각 청크 크기:")
                        
                        for i, chunk in enumerate(chunks, 1):
                            chunk_stats = processor.get_summary_stats(chunk)
                            print(f"    • 청크 {i}: {len(chunk):,} 문자, "
                                  f"{chunk_stats['words']:,} 단어, "
                                  f"{chunk_stats['sentences']:,} 문장")
                        
                        # 첫 번째 청크 미리보기
                        first_chunk = chunks[0]
                        chunk_preview_length = 500
                        
                        print(f"\n  - 첫 번째 청크 미리보기 (처음 {chunk_preview_length}자):")
                        print("    " + "-" * 70)
                        for line in first_chunk[:chunk_preview_length].split('\n')[:10]:
                            if line.strip():
                                print(f"    {line[:74]}")
                        if len(first_chunk) > chunk_preview_length:
                            print(f"    ... (총 {len(first_chunk):,}자 중 {chunk_preview_length}자만 표시)")
                        print("    " + "-" * 70)
                        
                        # 청크들을 파일로 저장
                        chunks_filename = f"{output_dir}/chunks_{timestamp}_{safe_filename}.txt"
                        
                        with open(chunks_filename, 'w', encoding='utf-8') as f:
                            f.write(f"URL: {url}\n")
                            f.write(f"설명: {description}\n")
                            f.write(f"청킹 시간: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
                            f.write(f"=" * 80 + "\n\n")
                            f.write(f"청킹 정보:\n")
                            f.write(f"  - 원본 텍스트 길이: {len(text):,} 문자\n")
                            f.write(f"  - 최대 청크 길이: {max_content_length:,} 문자\n")
                            f.write(f"  - 생성된 청크 수: {len(chunks)}\n")
                            f.write(f"\n" + "=" * 80 + "\n\n")
                            
                            for i, chunk in enumerate(chunks, 1):
                                chunk_stats = processor.get_summary_stats(chunk)
                                f.write(f"\n{'=' * 80}\n")
                                f.write(f"청크 {i}/{len(chunks)}\n")
                                f.write(f"{'=' * 80}\n")
                                f.write(f"크기: {len(chunk):,} 문자\n")
                                f.write(f"통계: {chunk_stats['words']:,} 단어, {chunk_stats['sentences']:,} 문장\n")
                                f.write(f"{'-' * 80}\n\n")
                                f.write(chunk)
                                f.write(f"\n\n")
                        
                        print(f"\n  💾 모든 청크 저장 완료:")
                        print(f"     {chunks_filename}")
                        
                        # 사용될 텍스트 (첫 번째 청크)
                        final_text = first_chunk
                        print(f"\n  ℹ️ 요약에는 첫 번째 청크가 사용됩니다 ({len(final_text):,} 문자)")
                    else:
                        print(f"\n✓ 텍스트 길이가 {max_content_length:,}자 이하입니다.")
                        print(f"  - 청킹이 필요하지 않습니다. (현재: {len(text):,} 문자)")
                        final_text = text
                    
                except ProcessError as e:
                    print(f"\n✗ 텍스트 추출 실패: {e}")
                    final_text = None
                    text = None
                    stats = None
                    metadata = None
                
                results.append({
                    "url": url,
                    "description": description,
                    "success": True,
                    "html_length": html_length,
                    "html_lines": html_lines,
                    "text_length": len(text) if text else 0,
                    "text_stats": stats,
                    "final_text_length": len(final_text) if final_text else 0,
                    "chunked": len(text) > max_content_length if text else False,
                    "text_file": text_filename if text else None,
                    "chunks_file": chunks_filename if len(text) > max_content_length else None
                })
                
            except FetchError as e:
                print(f"\n✗ Fetch 실패: {e}")
                results.append({
                    "url": url,
                    "description": description,
                    "success": False,
                    "error": str(e)
                })
                
            except Exception as e:
                print(f"\n✗ 예외 발생: {e}")
                results.append({
                    "url": url,
                    "description": description,
                    "success": False,
                    "error": str(e)
                })
        
        # 리소스 정리
        fetcher.cleanup()
        print("\n✓ 리소스 정리 완료")
        
        # 전체 결과 요약
        print("\n" + "=" * 80)
        print("테스트 결과 요약")
        print("=" * 80)
        
        success_count = sum(1 for r in results if r["success"])
        total_count = len(results)
        
        for idx, result in enumerate(results, 1):
            status = "✓ 성공" if result["success"] else "✗ 실패"
            print(f"\n[{idx}] {result['description']}")
            print(f"    URL: {result['url']}")
            print(f"    상태: {status}")
            
            if result["success"]:
                print(f"    [1단계] HTML: {result['html_length']:,} 문자, {result['html_lines']:,} 줄")
                print(f"    [2단계] 추출된 텍스트: {result['text_length']:,} 문자")
                if result['text_stats']:
                    stats = result['text_stats']
                    print(f"             ({stats['words']:,} 단어, {stats['sentences']:,} 문장)")
                if result.get('text_file'):
                    print(f"             💾 저장: {result['text_file']}")
                print(f"    [4단계] 청킹 여부: {'예 (첫 청크만 사용)' if result['chunked'] else '아니오'}")
                print(f"             최종 텍스트: {result['final_text_length']:,} 문자")
                if result.get('chunks_file'):
                    print(f"             💾 저장: {result['chunks_file']}")
            else:
                print(f"    오류: {result.get('error', 'Unknown')}")
        
        print(f"\n총 {total_count}개 테스트 중 {success_count}개 성공")
        
        # 저장된 파일 목록
        saved_files = []
        for result in results:
            if result.get('text_file'):
                saved_files.append(result['text_file'])
            if result.get('chunks_file'):
                saved_files.append(result['chunks_file'])
        
        if saved_files:
            print(f"\n📁 저장된 파일 목록 ({len(saved_files)}개):")
            for file in saved_files:
                print(f"   - {file}")
        
        if success_count == total_count:
            print("\n🎉 모든 Fetcher 테스트가 성공했습니다!")
            return True
        else:
            print(f"\n⚠️ {total_count - success_count}개 테스트가 실패했습니다.")
            return False
            
    except Exception as e:
        print(f"\n✗ 치명적 오류 발생: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_fetcher_with_custom_url():
    """사용자 정의 URL로 Fetcher와 ContentProcessor를 테스트합니다."""
    print("\n" + "=" * 80)
    print("사용자 정의 URL 테스트")
    print("=" * 80)
    
    custom_url = input("\n테스트할 URL을 입력하세요 (Enter를 누르면 건너뜀): ").strip()
    
    if not custom_url:
        print("건너뜀")
        return True
    
    try:
        # 결과 저장 디렉토리
        output_dir = "test_results"
        if not os.path.exists(output_dir):
            os.makedirs(output_dir)
        
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        
        fetcher = FetcherFactory.create('requests')
        processor = ContentProcessor()
        
        # 1단계: HTML 가져오기
        print(f"\n[1단계] HTML 가져오는 중: {custom_url}")
        html = fetcher.fetch(custom_url, timeout=20)
        
        print(f"\n✓ HTML 가져오기 성공!")
        print(f"  HTML 크기: {len(html):,} 문자")
        print(f"\n  HTML 미리보기 (처음 1000자):")
        print("  " + "-" * 70)
        for line in html[:1000].split('\n')[:20]:
            print(f"  {line[:74]}")
        print("  " + "-" * 70)
        
        # 2단계: 텍스트 추출
        print(f"\n[2단계] 텍스트 추출 중...")
        text = processor.extract_text(html)
        stats = processor.get_summary_stats(text)
        
        print(f"\n✓ 텍스트 추출 성공!")
        print(f"  텍스트 크기: {len(text):,} 문자")
        print(f"  통계: {stats['words']:,} 단어, {stats['sentences']:,} 문장")
        print(f"\n  텍스트 미리보기 (처음 1000자):")
        print("  " + "-" * 70)
        for line in text[:1000].split('\n')[:20]:
            if line.strip():
                print(f"  {line[:74]}")
        print("  " + "-" * 70)
        
        # 텍스트 저장
        safe_filename = custom_url.replace("https://", "").replace("http://", "").replace("/", "_").replace(":", "_")
        text_filename = f"{output_dir}/text_{timestamp}_custom_{safe_filename}.txt"
        
        with open(text_filename, 'w', encoding='utf-8') as f:
            f.write(f"URL: {custom_url}\n")
            f.write(f"추출 시간: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
            f.write(f"=" * 80 + "\n\n")
            f.write(f"텍스트 통계:\n")
            f.write(f"  - 문자 수: {stats['characters']:,}\n")
            f.write(f"  - 단어 수: {stats['words']:,}\n")
            f.write(f"  - 문장 수: {stats['sentences']:,}\n")
            f.write(f"  - 문단 수: {stats['paragraphs']:,}\n")
            f.write(f"\n" + "=" * 80 + "\n")
            f.write(f"추출된 텍스트 전체:\n")
            f.write(f"=" * 80 + "\n\n")
            f.write(text)
        
        print(f"\n  💾 추출된 텍스트 전체 저장 완료:")
        print(f"     {text_filename}")
        
        # 4단계: 청킹 (필요시)
        from config import get_max_content_chars, OLLAMA_MODEL
        max_content_length = get_max_content_chars(OLLAMA_MODEL)
        print(f"\n[4단계] 텍스트 청킹 확인... (모델 최대: {max_content_length:,}자)")
        
        if len(text) > max_content_length:
            chunks = processor.chunk_text(text, max_length=max_content_length)
            print(f"\n✓ 청킹 필요! {len(chunks)}개 청크 생성됨")
            for i, chunk in enumerate(chunks, 1):
                print(f"  청크 {i}: {len(chunk):,} 문자")
            
            # 청크 저장
            chunks_filename = f"{output_dir}/chunks_{timestamp}_custom_{safe_filename}.txt"
            
            with open(chunks_filename, 'w', encoding='utf-8') as f:
                f.write(f"URL: {custom_url}\n")
                f.write(f"청킹 시간: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
                f.write(f"=" * 80 + "\n\n")
                f.write(f"청킹 정보:\n")
                f.write(f"  - 원본 텍스트 길이: {len(text):,} 문자\n")
                f.write(f"  - 최대 청크 길이: {max_content_length:,} 문자\n")
                f.write(f"  - 생성된 청크 수: {len(chunks)}\n")
                f.write(f"\n" + "=" * 80 + "\n\n")
                
                for i, chunk in enumerate(chunks, 1):
                    chunk_stats = processor.get_summary_stats(chunk)
                    f.write(f"\n{'=' * 80}\n")
                    f.write(f"청크 {i}/{len(chunks)}\n")
                    f.write(f"{'=' * 80}\n")
                    f.write(f"크기: {len(chunk):,} 문자\n")
                    f.write(f"통계: {chunk_stats['words']:,} 단어, {chunk_stats['sentences']:,} 문장\n")
                    f.write(f"{'-' * 80}\n\n")
                    f.write(chunk)
                    f.write(f"\n\n")
            
            print(f"\n  💾 모든 청크 저장 완료:")
            print(f"     {chunks_filename}")
        else:
            print(f"\n✓ 청킹 불필요 (텍스트 길이: {len(text):,} 문자)")
        
        fetcher.cleanup()
        return True
        
    except FetchError as e:
        print(f"\n✗ Fetch 실패: {e}")
        return False
    except ProcessError as e:
        print(f"\n✗ 텍스트 추출 실패: {e}")
        return False
    except Exception as e:
        print(f"\n✗ 예외 발생: {e}")
        return False


def main():
    """메인 테스트 함수"""
    print("\n" + "=" * 80)
    print("Fetcher 및 ContentProcessor 워크플로우 테스트")
    print("=" * 80)
    print("\n테스트 단계:")
    print("  [1단계] HTML 가져오기 (Fetcher)")
    print("  [2단계] 텍스트 추출 및 정제 (ContentProcessor)")
    print("  [4단계] 텍스트 청킹 (ContentProcessor)")
    print("=" * 80 + "\n")
    
    # 기본 테스트 실행
    basic_result = test_fetcher_output()
    
    # 사용자 정의 URL 테스트 (선택적)
    custom_result = test_fetcher_with_custom_url()
    
    # 최종 결과
    print("\n" + "=" * 80)
    print("최종 결과")
    print("=" * 80)
    
    if basic_result and custom_result:
        print("\n✓ 모든 테스트가 완료되었습니다!")
        return 0
    else:
        print("\n⚠️ 일부 테스트가 실패했습니다.")
        return 1


if __name__ == "__main__":
    sys.exit(main())
