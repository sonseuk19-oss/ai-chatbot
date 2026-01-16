"""
Google News RSS 기반 뉴스 수집 모듈 + Playwright 크롤링 지원
"""
import feedparser
from typing import List, Dict
from datetime import datetime


class NewsCollector:
    """Google News에서 뉴스를 수집하는 클래스 (RSS 기반)"""
    
    # Google News RSS 피드 URL
    GOOGLE_NEWS_RSS_BASE = "https://news.google.com/rss/search?q={query}&hl={lang}&gl={country}"
    
    def __init__(self, lang: str = "ko", country: str = "KR"):
        """
        Args:
            lang: 언어 코드 (기본값: 한국어)
            country: 국가 코드 (기본값: 한국)
        """
        self.lang = lang
        self.country = country
    
    def get_news(self, query: str, max_results: int = 5) -> List[Dict]:
        """
        특정 쿼리로 뉴스를 검색합니다. (RSS 방식)
        
        Args:
            query: 검색 쿼리
            max_results: 최대 결과 수
            
        Returns:
            뉴스 정보 리스트
        """
        url = self.GOOGLE_NEWS_RSS_BASE.format(
            query=query,
            lang=self.lang,
            country=self.country
        )
        
        try:
            feed = feedparser.parse(url)
            
            if not feed.entries:
                return []
            
            news_list = []
            for entry in feed.entries[:max_results]:
                # HTML 태그 제거
                summary = entry.get("summary", "")
                summary = summary.replace("<br>", "\n").replace("<br/>", "\n")
                # HTML 태그 완전 제거
                import re
                summary = re.sub(r'<[^>]+>', '', summary)
                
                news_item = {
                    "title": entry.get("title", "제목 없음"),
                    "link": entry.get("link", ""),
                    "published": entry.get("published", ""),
                    "summary": summary[:300],  # 요약은 300자까지
                    "source": entry.get("source", {}).get("title", "알 수 없음"),
                    "crawler": "rss"
                }
                news_list.append(news_item)
            
            return news_list
            
        except Exception as e:
            print(f"뉴스 수집 중 오류 발생: {e}")
            return []
    
    async def get_news_async(self, query: str, source: str = "naver", max_results: int = 5) -> List[Dict]:
        """
        비동기 방식으로 크롤링을 통해 뉴스를 검색합니다.
        
        Args:
            query: 검색 쿼리
            source: 크롤링 소스 (naver, yonhap, daily)
            max_results: 최대 결과 수
            
        Returns:
            뉴스 정보 리스트
        """
        try:
            from playwright_crawler import PlaywrightCrawler
            crawler = PlaywrightCrawler()
            return crawler.get_news_sync(query, source, max_results)
        except Exception as e:
            print(f"크롤링 중 오류 발생: {e}")
            return []
    
    def format_news_for_display(self, news_list: List[Dict], query: str = "") -> str:
        """
        뉴스를 표시용 포맷으로 변환합니다.
        
        Args:
            news_list: 뉴스 정보 리스트
            query: 검색 쿼리 (선택사항)
            
        Returns:
            포맷된 문자열
        """
        if not news_list:
            return f"'{query}'에 관한 뉴스를 찾을 수 없습니다."
        
        formatted = f"📰 **'{query}' 관련 뉴스** ({len(news_list)}건)\n\n"
        
        for i, news in enumerate(news_list, 1):
            formatted += f"**{i}. {news['title']}**\n"
            formatted += f"📌 출처: {news['source']}\n"
            
            # 요약 텍스트 포함
            if news['summary']:
                formatted += f"📝 요약: {news['summary']}\n"
            
            # 발행일
            if news['published']:
                formatted += f"🕐 발행: {news['published']}\n"
            
            formatted += f"🔗 [기사 보기]({news['link']})\n"
            formatted += "---\n"
        
        return formatted
    
    def format_news_for_ai(self, news_list: List[Dict], query: str = "") -> str:
        """
        AI가 처리하기 위한 뉴스 포맷입니다. (매우 간단하게)
        
        Args:
            news_list: 뉴스 정보 리스트
            query: 검색 쿼리
            
        Returns:
            AI 처리용 포맷된 문자열
        """
        if not news_list:
            return f"'{query}' 뉴스 없음"
        
        formatted = f"'{query}' 뉴스 {len(news_list)}건:\n"
        
        for i, news in enumerate(news_list, 1):
            # 매우 간단하게만
            formatted += f"{i}. {news['title'][:80]}\n"
        
        return formatted
