"""
기사 검색 요청 감지 및 처리 모듈
"""
from news_collector import NewsCollector
from typing import Tuple, Optional


class NewsHandler:
    """사용자 입력에서 기사 검색 요청을 감지하고 처리합니다."""
    
    # 기사 검색 관련 키워드
    NEWS_KEYWORDS = [
        "뉴스", "기사", "검색", "뭐야", "뭐라고", "어떻게", "요즘",
        "최근", "소식", "정보", "알아봐", "알려줘", "찾아줘",
        "어떤", "무슨", "뭐", "현황", "동향", "상황",
        "소개", "설명", "정리", "정보 주", "알려", "찾", "검"
    ]
    
    def __init__(self):
        """NewsHandler 초기화"""
        self.news_collector = NewsCollector()
    
    def detect_news_query(self, user_input: str) -> Tuple[bool, Optional[str]]:
        """
        사용자 입력이 기사 검색 요청인지 판단합니다.
        
        Args:
            user_input: 사용자의 입력 텍스트
            
        Returns:
            (기사 검색 여부, 검색 쿼리)
        """
        input_lower = user_input.lower().strip()
        
        # 키워드 검사
        has_news_keyword = any(kw in input_lower for kw in self.NEWS_KEYWORDS)
        
        if not has_news_keyword:
            return False, None
        
        # 특정 패턴 제외 (단순한 인사, 감정 표현 등)
        exclude_patterns = ["안녕", "안녕하세요", "반가워", "고마워", "감사", "죄송", "미안", "도움", "안될까"]
        if any(pattern in input_lower for pattern in exclude_patterns):
            return False, None
        
        # 검색 쿼리 추출 (기사/뉴스 관련 표현 제거)
        query = user_input.strip()
        
        for keyword in ["뉴스", "기사", "검색", "요즘", "최근", "소식", "찾아줘", "알려줘", "알아봐"]:
            if keyword in query:
                # 키워드 근처의 텍스트를 쿼리로 사용
                idx = query.find(keyword)
                # 키워드 앞뒤로 텍스트 추출
                before = query[:idx].strip()
                after = query[idx + len(keyword):].strip()
                
                # 가장 의미있는 부분을 쿼리로 사용
                if after and len(after) > 1:
                    query = after
                elif before and len(before) > 1:
                    query = before
                break
        
        # 검색 쿼리가 너무 짧으면 기사 검색 아님
        if len(query) < 2:
            return False, None
        
        return True, query
    
    def search_news(self, query: str, max_results: int = 3) -> str:
        """
        기사를 검색하고 포맷된 결과를 반환합니다.
        
        Args:
            query: 검색 쿼리
            max_results: 최대 결과 수
            
        Returns:
            포맷된 기사 정보
        """
        news_list = self.news_collector.get_news(query, max_results=max_results)
        
        if not news_list:
            return f"'{query}'에 대한 뉴스를 찾을 수 없습니다."
        
        # AI가 활용할 수 있는 포맷으로 반환
        return self.news_collector.format_news_for_ai(news_list, query)
    
    def get_news_context(self, user_input: str, max_results: int = 3) -> Optional[str]:
        """
        사용자 입력을 분석하여 필요시 기사 검색 결과를 반환합니다.
        
        Args:
            user_input: 사용자의 입력
            max_results: 최대 결과 수
            
        Returns:
            기사 검색 결과 또는 None
        """
        is_news_query, query = self.detect_news_query(user_input)
        
        if not is_news_query or not query:
            return None
        
        return self.search_news(query, max_results)
