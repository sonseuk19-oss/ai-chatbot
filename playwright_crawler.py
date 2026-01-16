"""
Playwright 기반 웹 크롤링 모듈
주요 뉴스 사이트에서 뉴스를 수집합니다.
"""
import asyncio
from playwright.async_api import async_playwright
from typing import List, Dict
from datetime import datetime
from bs4 import BeautifulSoup
import re


class PlaywrightCrawler:
    """Playwright를 사용한 웹 크롤러"""
    
    def __init__(self):
        """크롤러 초기화"""
        self.timeout = 10000  # 10초
    
    async def crawl_naver_news(self, query: str, max_results: int = 5) -> List[Dict]:
        """
        네이버 뉴스에서 뉴스를 크롤링합니다.
        
        Args:
            query: 검색어
            max_results: 최대 결과 수
            
        Returns:
            뉴스 정보 리스트
        """
        async with async_playwright() as p:
            browser = await p.chromium.launch(headless=True)
            page = await browser.new_page()
            
            try:
                # 네이버 뉴스 검색 URL
                url = f"https://search.naver.com/search.naver?where=news&query={query}&sort=0"
                await page.goto(url, wait_until="networkidle", timeout=self.timeout)
                
                # 페이지 내용 가져오기
                content = await page.content()
                soup = BeautifulSoup(content, 'html.parser')
                
                news_list = []
                articles = soup.find_all('li', class_='bx')
                
                for article in articles[:max_results]:
                    try:
                        title_elem = article.find('a', class_='news_tit')
                        link_elem = article.find('a', class_='info')
                        
                        if not title_elem or not link_elem:
                            continue
                        
                        title = title_elem.get('title', '제목 없음')
                        link = title_elem.get('href', '')
                        
                        # 출처와 날짜
                        source_elem = article.find('a', class_='press')
                        source = source_elem.text if source_elem else '출처 없음'
                        
                        # 요약
                        desc_elem = article.find('dd', class_='desc')
                        summary = desc_elem.text if desc_elem else ''
                        
                        # 날짜
                        date_elem = article.find('span', class_='date')
                        published = date_elem.text if date_elem else datetime.now().isoformat()
                        
                        news_item = {
                            "title": title,
                            "link": link,
                            "published": published,
                            "summary": summary[:300],
                            "source": source.strip(),
                            "crawler": "naver"
                        }
                        news_list.append(news_item)
                    except Exception as e:
                        print(f"기사 파싱 오류: {e}")
                        continue
                
                return news_list
                
            except Exception as e:
                print(f"네이버 뉴스 크롤링 오류: {e}")
                return []
            finally:
                await browser.close()
    
    async def crawl_yonhap_news(self, query: str, max_results: int = 5) -> List[Dict]:
        """
        연합뉴스에서 뉴스를 크롤링합니다.
        
        Args:
            query: 검색어
            max_results: 최대 결과 수
            
        Returns:
            뉴스 정보 리스트
        """
        async with async_playwright() as p:
            browser = await p.chromium.launch(headless=True)
            page = await browser.new_page()
            
            try:
                # 연합뉴스 검색 URL
                url = f"https://www.yonhapnewstv.co.kr/search/searchList?query={query}"
                await page.goto(url, wait_until="networkidle", timeout=self.timeout)
                
                content = await page.content()
                soup = BeautifulSoup(content, 'html.parser')
                
                news_list = []
                articles = soup.find_all('div', class_='list-box')
                
                for article in articles[:max_results]:
                    try:
                        title_elem = article.find('h3', class_='title')
                        link_elem = article.find('a')
                        
                        if not title_elem or not link_elem:
                            continue
                        
                        title = title_elem.text.strip()
                        link = link_elem.get('href', '')
                        
                        # 요약
                        desc_elem = article.find('p', class_='desc')
                        summary = desc_elem.text.strip() if desc_elem else ''
                        
                        # 날짜
                        date_elem = article.find('span', class_='date')
                        published = date_elem.text if date_elem else datetime.now().isoformat()
                        
                        news_item = {
                            "title": title,
                            "link": link if link.startswith('http') else f"https://www.yonhapnewstv.co.kr{link}",
                            "published": published,
                            "summary": summary[:300],
                            "source": "연합뉴스",
                            "crawler": "yonhap"
                        }
                        news_list.append(news_item)
                    except Exception as e:
                        print(f"기사 파싱 오류: {e}")
                        continue
                
                return news_list
                
            except Exception as e:
                print(f"연합뉴스 크롤링 오류: {e}")
                return []
            finally:
                await browser.close()
    
    async def crawl_daily_news(self, query: str, max_results: int = 5) -> List[Dict]:
        """
        매일경제에서 뉴스를 크롤링합니다.
        
        Args:
            query: 검색어
            max_results: 최대 결과 수
            
        Returns:
            뉴스 정보 리스트
        """
        async with async_playwright() as p:
            browser = await p.chromium.launch(headless=True)
            page = await browser.new_page()
            
            try:
                # 매일경제 검색 URL
                url = f"https://www.mk.co.kr/search/?q={query}"
                await page.goto(url, wait_until="networkidle", timeout=self.timeout)
                
                content = await page.content()
                soup = BeautifulSoup(content, 'html.parser')
                
                news_list = []
                articles = soup.find_all('div', class_='article-item')
                
                for article in articles[:max_results]:
                    try:
                        title_elem = article.find('h3', class_='title')
                        link_elem = article.find('a')
                        
                        if not title_elem or not link_elem:
                            continue
                        
                        title = title_elem.text.strip()
                        link = link_elem.get('href', '')
                        
                        # 요약
                        desc_elem = article.find('p', class_='summary')
                        summary = desc_elem.text.strip() if desc_elem else ''
                        
                        # 날짜
                        date_elem = article.find('span', class_='date')
                        published = date_elem.text if date_elem else datetime.now().isoformat()
                        
                        news_item = {
                            "title": title,
                            "link": link if link.startswith('http') else f"https://www.mk.co.kr{link}",
                            "published": published,
                            "summary": summary[:300],
                            "source": "매일경제",
                            "crawler": "daily"
                        }
                        news_list.append(news_item)
                    except Exception as e:
                        print(f"기사 파싱 오류: {e}")
                        continue
                
                return news_list
                
            except Exception as e:
                print(f"매일경제 크롤링 오류: {e}")
                return []
            finally:
                await browser.close()
    
    def get_news_sync(self, query: str, source: str = "naver", max_results: int = 5) -> List[Dict]:
        """
        동기 방식으로 뉴스를 가져옵니다. (Streamlit 호환)
        
        Args:
            query: 검색어
            source: 뉴스 소스 (naver, yonhap, daily)
            max_results: 최대 결과 수
            
        Returns:
            뉴스 정보 리스트
        """
        try:
            if source == "naver":
                return asyncio.run(self.crawl_naver_news(query, max_results))
            elif source == "yonhap":
                return asyncio.run(self.crawl_yonhap_news(query, max_results))
            elif source == "daily":
                return asyncio.run(self.crawl_daily_news(query, max_results))
            else:
                print(f"지원하지 않는 소스: {source}")
                return []
        except Exception as e:
            print(f"크롤링 중 오류: {e}")
            return []
