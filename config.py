"""
환경 변수 관리 모듈
"""
import os
from dotenv import load_dotenv

# .env 파일에서 환경 변수 로드
load_dotenv()

# GMS API 설정 (SSAFY GPT-5 nano)
GMS_KEY = os.getenv("GMS_KEY")
GMS_API_BASE = os.getenv("GMS_API_BASE", "https://gms.ssafy.io/gmsapi/api.openai.com/v1")

# 모델 설정
MODEL_NAME = "gpt-5-nano"  # GMS의 GPT-5 nano 모델

# API Key 검증
if not GMS_KEY:
    raise ValueError(
        "GMS_KEY 환경 변수가 설정되지 않았습니다. "
        ".env 파일을 확인하세요."
    )
