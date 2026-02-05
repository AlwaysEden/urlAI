# Python 3.9 기반 이미지
FROM python:3.9-slim

# 메타데이터
LABEL maintainer="urlAI"
LABEL description="URL 요약 LLM 서비스 - Ollama 기반 웹 콘텐츠 요약"

# 작업 디렉토리 설정
WORKDIR /app

# 시스템 의존성 설치
# - gcc: Python 패키지 컴파일용
# - curl: 헬스체크용
RUN apt-get update && apt-get install -y \
    gcc \
    curl \
    && rm -rf /var/lib/apt/lists/*

# Python 의존성 파일 복사 및 설치
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# 애플리케이션 코드 복사
COPY config.py .
COPY app.py .
COPY src/ ./src/

# Streamlit 포트 노출
EXPOSE 8501

# 헬스체크 설정
HEALTHCHECK --interval=30s --timeout=10s --start-period=5s --retries=3 \
    CMD curl --fail http://localhost:8501/_stcore/health || exit 1

# Streamlit 실행
# --server.address 0.0.0.0: 모든 네트워크 인터페이스에서 접속 허용
# --server.port 8501: 기본 포트
# --server.headless true: 헤드리스 모드 (브라우저 자동 열기 비활성화)
CMD ["streamlit", "run", "app.py", \
     "--server.address", "0.0.0.0", \
     "--server.port", "8501", \
     "--server.headless", "true"]
