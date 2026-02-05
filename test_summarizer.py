"""
Summarizer 결과물 테스트 스크립트

요약기의 결과물(구조화된 요약)을 확인하는 테스트입니다.
"""
import sys
import json
from src.summarizers.factory import SummarizerFactory
from src.exceptions import SummarizeError


def test_summarizer_output():
    """Summarizer의 요약 결과물을 테스트합니다."""
    print("=" * 80)
    print("Summarizer 결과물 테스트")
    print("=" * 80)
    
    # 테스트용 텍스트 샘플들
    test_samples = [
        {
            "name": "AI 기술 소개",
            "text": """
            인공지능(AI)은 컴퓨터 시스템이 인간의 지능을 모방하도록 설계된 기술입니다.
            머신러닝은 데이터로부터 패턴을 학습하는 AI의 핵심 기술입니다.
            딥러닝은 인공 신경망을 사용하여 복잡한 패턴을 인식합니다.
            최근 ChatGPT와 같은 대규모 언어 모델(LLM)이 큰 주목을 받고 있습니다.
            이러한 모델들은 자연어 처리, 번역, 요약 등 다양한 작업을 수행할 수 있습니다.
            AI는 의료 진단, 금융 분석, 자율주행, 교육 등 다양한 분야에서 활용되고 있습니다.
            앞으로 AI 기술은 더욱 발전하여 우리 삶의 많은 부분을 변화시킬 것으로 예상됩니다.
            """
        },
        {
            "name": "기후 변화",
            "text": """
            기후 변화는 지구 온난화로 인한 전 세계적인 환경 문제입니다.
            화석 연료 사용으로 인한 온실가스 배출이 주요 원인입니다.
            해수면 상승, 극한 기후 현상, 생물 다양성 감소 등의 영향이 나타나고 있습니다.
            세계 각국은 탄소 중립 목표를 설정하고 재생 에너지 전환을 추진하고 있습니다.
            개인 차원에서도 에너지 절약, 재활용, 친환경 제품 사용 등의 실천이 중요합니다.
            기후 변화 대응은 현 세대가 해결해야 할 가장 중요한 과제 중 하나입니다.
            """
        },
        {
            "name": "건강한 식습관",
            "text": """
            균형 잡힌 식사는 건강한 삶의 기초입니다.
            신선한 채소와 과일을 충분히 섭취하는 것이 중요합니다.
            가공식품과 설탕 섭취를 줄이고 통곡물을 선택하는 것이 좋습니다.
            적절한 단백질 섭취는 근육 건강과 면역력 유지에 필수적입니다.
            충분한 수분 섭취와 규칙적인 식사 시간을 유지해야 합니다.
            건강한 식습관은 만성 질환 예방과 삶의 질 향상에 도움이 됩니다.
            """
        }
    ]
    
    try:
        # Summarizer 생성
        print("\nSummarizer 초기화 중...")
        print("※ Ollama 서버가 실행 중이어야 합니다. (ollama serve)")
        
        summarizer = SummarizerFactory.create('ollama', model='hf.co/mradermacher/Qwen-2.5-7B-Reasoning-GGUF:Q4_K_M')
        print(f"✓ Summarizer 생성 성공: {type(summarizer).__name__}\n")
        
        results = []
        
        for idx, sample in enumerate(test_samples, 1):
            name = sample["name"]
            text = sample["text"]
            
            print(f"\n{'=' * 80}")
            print(f"[테스트 {idx}/{len(test_samples)}] {name}")
            print("=" * 80)
            
            print(f"\n원본 텍스트 ({len(text)} 문자):")
            print("-" * 80)
            print(text.strip())
            print("-" * 80)
            
            try:
                print("\n⏳ 요약 생성 중... (시간이 걸릴 수 있습니다)")
                
                # 요약 생성
                summary = summarizer.summarize(text)
                
                # 결과 검증
                has_title = "title" in summary and summary["title"]
                has_main_points = "main_points" in summary and isinstance(summary["main_points"], list)
                has_conclusion = "conclusion" in summary and summary["conclusion"]
                
                print(f"\n✓ 요약 생성 성공!")
                print(f"\n구조 검증:")
                print(f"  • title 필드: {'있음 ✓' if has_title else '없음 ✗'}")
                print(f"  • main_points 필드: {'있음 (리스트) ✓' if has_main_points else '없음 ✗'}")
                print(f"  • conclusion 필드: {'있음 ✓' if has_conclusion else '없음 ✗'}")
                
                # 요약 결과 출력
                print(f"\n📋 요약 결과:")
                print("=" * 80)
                
                print(f"\n📌 제목:")
                print(f"   {summary.get('title', 'N/A')}")
                
                print(f"\n📝 주요 내용:")
                main_points = summary.get('main_points', [])
                if main_points:
                    for i, point in enumerate(main_points, 1):
                        print(f"   {i}. {point}")
                else:
                    print("   없음")
                
                print(f"\n💡 결론:")
                conclusion_lines = summary.get('conclusion', 'N/A').split('\n')
                for line in conclusion_lines:
                    if line.strip():
                        print(f"   {line.strip()}")
                
                print("\n" + "=" * 80)
                
                # JSON 형식으로도 출력
                print(f"\nJSON 형식:")
                print("-" * 80)
                print(json.dumps(summary, ensure_ascii=False, indent=2))
                print("-" * 80)
                
                results.append({
                    "name": name,
                    "success": True,
                    "summary": summary,
                    "valid_structure": has_title and has_main_points and has_conclusion
                })
                
            except SummarizeError as e:
                print(f"\n✗ 요약 실패: {e}")
                results.append({
                    "name": name,
                    "success": False,
                    "error": str(e)
                })
                
            except Exception as e:
                print(f"\n✗ 예외 발생: {e}")
                results.append({
                    "name": name,
                    "success": False,
                    "error": str(e)
                })
        
        # 전체 결과 요약
        print("\n" + "=" * 80)
        print("테스트 결과 요약")
        print("=" * 80)
        
        success_count = sum(1 for r in results if r["success"])
        total_count = len(results)
        valid_structure_count = sum(1 for r in results if r.get("valid_structure", False))
        
        for idx, result in enumerate(results, 1):
            status = "✓ 성공" if result["success"] else "✗ 실패"
            print(f"\n[{idx}] {result['name']}")
            print(f"    상태: {status}")
            
            if result["success"]:
                summary = result["summary"]
                print(f"    제목: {summary.get('title', 'N/A')[:60]}...")
                print(f"    주요 내용 개수: {len(summary.get('main_points', []))}")
                print(f"    구조 유효성: {'✓ 유효' if result.get('valid_structure') else '✗ 무효'}")
            else:
                print(f"    오류: {result.get('error', 'Unknown')[:60]}...")
        
        print(f"\n{'=' * 80}")
        print(f"총 {total_count}개 테스트")
        print(f"  • 성공: {success_count}개")
        print(f"  • 유효한 구조: {valid_structure_count}개")
        print(f"  • 실패: {total_count - success_count}개")
        
        if success_count == total_count and valid_structure_count == total_count:
            print("\n🎉 모든 Summarizer 테스트가 성공했습니다!")
            return True
        elif success_count > 0:
            print(f"\n⚠️ 일부 테스트가 실패하거나 구조가 유효하지 않습니다.")
            return False
        else:
            print(f"\n❌ 모든 테스트가 실패했습니다.")
            return False
            
    except Exception as e:
        print(f"\n✗ 치명적 오류 발생: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_summarizer_with_custom_text():
    """사용자 정의 텍스트로 Summarizer를 테스트합니다."""
    print("\n" + "=" * 80)
    print("사용자 정의 텍스트 테스트")
    print("=" * 80)
    
    print("\n요약할 텍스트를 입력하세요.")
    print("(여러 줄 입력 가능, 입력 완료 후 빈 줄에서 Ctrl+D 또는 Ctrl+Z)")
    print("-" * 80)
    
    try:
        lines = []
        while True:
            try:
                line = input()
                lines.append(line)
            except EOFError:
                break
        
        custom_text = '\n'.join(lines).strip()
        
        if not custom_text:
            print("\n입력된 텍스트가 없습니다. 건너뜀")
            return True
        
        print("\n입력된 텍스트:")
        print("-" * 80)
        print(custom_text)
        print("-" * 80)
        
        summarizer = SummarizerFactory.create('ollama', model='llama3')
        
        print("\n⏳ 요약 생성 중...")
        summary = summarizer.summarize(custom_text)
        
        print(f"\n✓ 요약 생성 성공!")
        print("\n📋 요약 결과:")
        print("=" * 80)
        print(f"\n제목: {summary.get('title')}")
        print(f"\n주요 내용:")
        for i, point in enumerate(summary.get('main_points', []), 1):
            print(f"  {i}. {point}")
        print(f"\n결론: {summary.get('conclusion')}")
        print("=" * 80)
        
        return True
        
    except KeyboardInterrupt:
        print("\n\n입력 취소됨")
        return True
    except SummarizeError as e:
        print(f"\n✗ 요약 실패: {e}")
        return False
    except Exception as e:
        print(f"\n✗ 예외 발생: {e}")
        return False


def main():
    """메인 테스트 함수"""
    print("\n" + "=" * 80)
    print("Summarizer 결과물 테스트 시작")
    print("=" * 80)
    
    print("\n⚠️ 중요: Ollama 서버가 실행 중이어야 합니다!")
    print("   터미널에서 다음 명령을 실행하세요:")
    print("   1. ollama serve")
    print("   2. ollama pull llama3")
    
    input("\n준비되었으면 Enter를 눌러 계속하세요...")
    
    # 기본 테스트 실행
    basic_result = test_summarizer_output()
    
    # 사용자 정의 텍스트 테스트 (선택적)
    print("\n" + "=" * 80)
    custom_choice = input("\n사용자 정의 텍스트로 테스트하시겠습니까? (y/n): ").strip().lower()
    
    if custom_choice == 'y':
        custom_result = test_summarizer_with_custom_text()
    else:
        custom_result = True
        print("사용자 정의 텍스트 테스트를 건너뜁니다.")
    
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
