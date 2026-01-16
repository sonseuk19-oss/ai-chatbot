"""
GMS API를 통한 LLM 상호작용 모듈
"""
from openai import OpenAI
from config import GMS_KEY, GMS_API_BASE, MODEL_NAME
from typing import List, Dict, Generator
from datetime import datetime


class LLMHandler:
    """GMS API와의 상호작용을 관리하는 클래스"""
    
    def __init__(self):
        """GMS 클라이언트 초기화"""
        self.client = OpenAI(
            api_key=GMS_KEY,
            base_url=GMS_API_BASE
        )
        self.model = MODEL_NAME
        self.conversation_history = []
        self.last_token_usage = 0
        self.total_token_usage = 0

    def add_message(self, role: str, content: str, timestamp: str = None):
        """
        대화 히스토리에 메시지 추가
        
        Args:
            role: 역할 ("user" 또는 "assistant")
            content: 메시지 내용
            timestamp: 타임스탬프 (선택사항)
        """
        message = {
            "role": role,
            "content": content,
            "timestamp": timestamp or datetime.now().strftime("%H:%M:%S")
        }
        self.conversation_history.append(message)
    
    def get_response(self, user_message: str, system_prompt: str = None, news_context: str = None) -> str:
        """
        사용자 메시지에 대한 응답을 받습니다.
        
        Args:
            user_message: 사용자의 메시지
            system_prompt: 시스템 프롬프트 (선택사항)
            news_context: 뉴스 컨텍스트 (선택사항)
            
        Returns:
            모델의 응답
        """
        # 주의: add_message는 이미 app.py에서 호출되므로 여기서 호출하면 중복됨
        # self.add_message("user", user_message)는 하지 않음!
        
        # API 요청용 메시지 구성 (타임스탬프 제외)
        messages = []
        
        # 시스템 프롬프트 추가 (있을 경우)
        if system_prompt:
            messages.append({
                "role": "system",
                "content": system_prompt
            })
        
        # 히스토리에서 role과 content만 추출
        for msg in self.conversation_history:
            messages.append({
                "role": msg.get("role"),
                "content": msg.get("content")
            })
        
        try:
            print(f"[DEBUG LLM] 메시지 구성: {messages}")
            
            response = self.client.chat.completions.create(
                model=self.model,
                messages=messages,
                max_completion_tokens=4000  # reasoning + 실제 응답 모두 포함
            )
            
            print(f"[DEBUG LLM] finish_reason: {response.choices[0].finish_reason}")
            print(f"[DEBUG LLM] usage: {response.usage}")
            
            # 토큰 사용량 저장
            usage = getattr(response, "usage", None)
            if usage:
                self.last_token_usage = usage.total_tokens
                self.total_token_usage += usage.total_tokens
            
            assistant_message = response.choices[0].message.content
            
            print(f"[DEBUG LLM] 추출된 메시지: '{assistant_message}'")
            
            # 응답이 비어있으면 기본 응답 제공
            if not assistant_message or not assistant_message.strip():
                assistant_message = "안녕하세요! 무엇을 도와드릴까요?"
                print(f"[WARNING LLM] 빈 응답 - 기본 메시지 사용")
            
            # 응답을 히스토리에 추가
            self.add_message("assistant", assistant_message)
            
            return assistant_message
            
        except Exception as e:
            error_message = f"API 호출 중 오류 발생: {str(e)}"
            print(f"[ERROR LLM] {error_message}")
            import traceback
            traceback.print_exc()
            return error_message

    def get_token_usage(self):
        """
        마지막 요청 토큰량, 누적 토큰량 반환
        """
        return self.last_token_usage, self.total_token_usage

    def clear_history(self):
        """대화 히스토리 초기화"""
        self.conversation_history = []
    
    def get_history(self) -> List[Dict]:
        """대화 히스토리 반환"""
        return self.conversation_history.copy()