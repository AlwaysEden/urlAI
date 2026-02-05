"""
Ollama 연결 테스트 스크립트
"""
import sys
import requests
import config


def test_ollama_connection():
    """Ollama 서버 연결을 테스트합니다."""
    print("=" * 60)
    print("Ollama 연결 테스트")
    print("=" * 60)
    
    # 설정 정보 출력
    print(f"\n📋 현재 설정:")
    print(f"  - Ollama Base URL: {config.OLLAMA_BASE_URL}")
    print(f"  - Ollama Model: {config.OLLAMA_MODEL}")
    
    # 연결 테스트
    print(f"\n🔍 Ollama 서버 연결 테스트...")
    
    try:
        # /api/tags 엔드포인트로 테스트
        url = f"{config.OLLAMA_BASE_URL}/api/tags"
        print(f"  요청 URL: {url}")
        
        response = requests.get(url, timeout=5)
        response.raise_for_status()
        
        data = response.json()
        models = data.get('models', [])
        
        print(f"✅ 연결 성공!")
        print(f"\n📦 설치된 모델 목록:")
        
        if models:
            model_found = False
            for model in models:
                model_name = model.get('name', 'Unknown')
                model_digest = model.get('digest', '')[:12]  # digest 앞 12자리
                size = model.get('size', 0) / (1024**3)  # GB로 변환
                print(f"  - {model_name} (ID: {model_digest}, {size:.2f} GB)")
                
                # 모델 ID 또는 이름으로 확인
                if (config.OLLAMA_MODEL in model_name or 
                    config.OLLAMA_MODEL in model_digest or
                    model_digest.startswith(config.OLLAMA_MODEL)):
                    model_found = True
            
            # 설정된 모델 확인
            if model_found:
                print(f"\n✅ 모델 '{config.OLLAMA_MODEL}'이(가) 설치되어 있습니다.")
            else:
                print(f"\n⚠️  모델 '{config.OLLAMA_MODEL}'을(를) 찾을 수 없습니다.")
                print(f"   모델 이름이나 ID를 확인해주세요.")
        else:
            print("  (설치된 모델이 없습니다)")
            print(f"\n⚠️  {config.OLLAMA_MODEL} 모델을 설치해주세요")
        
        return True
        
    except requests.exceptions.ConnectionError:
        print(f"❌ 연결 실패: Ollama 서버에 연결할 수 없습니다.")
        print(f"\n💡 해결 방법:")
        
        if config.WSL_HOST_IP != 'localhost':
            print(f"  WSL 환경이 감지되었습니다.")
            print(f"  1. Windows에서 Ollama가 실행 중인지 확인하세요")
            print(f"  2. Windows 방화벽에서 포트 11434를 허용하세요")
            print(f"  3. 다음 명령으로 수동 테스트:")
            print(f"     curl http://{config.WSL_HOST_IP}:11434/api/tags")
        else:
            print(f"  1. Ollama 서버를 시작하세요: ollama serve")
            print(f"  2. Ollama가 설치되지 않았다면: https://ollama.com/download")
        
        return False
        
    except requests.exceptions.Timeout:
        print(f"❌ 타임아웃: Ollama 서버가 응답하지 않습니다.")
        return False
        
    except Exception as e:
        print(f"❌ 오류 발생: {str(e)}")
        return False


def get_model_name_from_id(model_id: str) -> str:
    """모델 ID로 전체 모델 이름을 조회합니다."""
    try:
        url = f"{config.OLLAMA_BASE_URL}/api/tags"
        response = requests.get(url, timeout=5)
        response.raise_for_status()
        
        data = response.json()
        models = data.get('models', [])
        
        for model in models:
            model_digest = model.get('digest', '')[:12]
            if model_id in model_digest or model_digest.startswith(model_id):
                return model.get('name', model_id)
        
        # 찾지 못하면 원래 ID 반환
        return model_id
        
    except Exception:
        return model_id


def test_model_generation():
    """간단한 텍스트 생성 테스트"""
    print(f"\n{'=' * 60}")
    print("모델 생성 테스트")
    print("=" * 60)
    
    try:
        from langchain_community.llms import Ollama
        
        # 모델 ID로 전체 모델 이름 조회
        model_name = get_model_name_from_id(config.OLLAMA_MODEL)
        
        print(f"\n🤖 모델 '{model_name}' (ID: {config.OLLAMA_MODEL})로 텍스트 생성 테스트...")
        
        llm = Ollama(
            model=model_name,
            base_url=config.OLLAMA_BASE_URL,
            timeout=30
        )
        
        prompt = "Hello, respond with just 'Hi there!'"
        print(f"  프롬프트: {prompt}")
        
        response = llm.invoke(prompt)
        print(f"  응답: {response[:100]}...")
        
        print(f"\n✅ 모델 생성 테스트 성공!")
        return True
        
    except Exception as e:
        print(f"❌ 모델 생성 실패: {str(e)}")
        print(f"   모델 ID '{config.OLLAMA_MODEL}'가 올바른지 확인해주세요.")
        return False


def main():
    """메인 테스트 함수"""
    print("\n" + "=" * 60)
    print("URL 요약 서비스 - Ollama 연결 테스트")
    print("=" * 60 + "\n")
    
    # 연결 테스트
    connection_ok = test_ollama_connection()
    
    if not connection_ok:
        print(f"\n⚠️  Ollama 서버 연결에 실패했습니다.")
        print(f"   위의 해결 방법을 따라 문제를 해결한 후 다시 시도하세요.")
        return 1
    
    # 모델 생성 테스트
    generation_ok = test_model_generation()
    
    # 최종 결과
    print(f"\n{'=' * 60}")
    print("테스트 결과 요약")
    print("=" * 60)
    print(f"Ollama 연결: {'✅ 성공' if connection_ok else '❌ 실패'}")
    print(f"모델 생성: {'✅ 성공' if generation_ok else '❌ 실패'}")
    
    if connection_ok and generation_ok:
        print(f"\n🎉 모든 테스트가 통과했습니다!")
        print(f"   이제 애플리케이션을 실행할 수 있습니다:")
        print(f"   streamlit run app.py")
        return 0
    else:
        print(f"\n⚠️  일부 테스트가 실패했습니다.")
        print(f"   문제를 해결한 후 다시 시도하세요.")
        return 1


if __name__ == "__main__":
    sys.exit(main())
