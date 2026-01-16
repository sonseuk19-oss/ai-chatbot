"""
정기적 기사 수집 스케줄러 모듈
"""
import schedule
import time
import threading
from datetime import datetime
from typing import List, Callable
from news_collector import NewsCollector
from database import NewsDatabase


class NewsScheduler:
    """정기적으로 기사를 수집하는 스케줄러"""
    
    def __init__(self, keywords: List[str] = None):
        """
        Args:
            keywords: 정기적으로 수집할 키워드 리스트
        """
        self.keywords = keywords or ["AI", "기술", "뉴스"]
        self.news_collector = NewsCollector()
        self.database = NewsDatabase()
        self.is_running = False
        self.scheduler_thread = None
    
    def schedule_daily_collection(self, hour: int = 9, minute: int = 0):
        """
        매일 특정 시간에 기사를 수집하도록 스케줄합니다.
        
        Args:
            hour: 시간 (0-23)
            minute: 분 (0-59)
        """
        time_str = f"{hour:02d}:{minute:02d}"
        schedule.every().day.at(time_str).do(self.collect_all_news)
        print(f"📅 매일 {time_str}에 기사 수집이 스케줄되었습니다.")
    
    def schedule_hourly_collection(self, keyword: str = None):
        """
        매시간 기사를 수집하도록 스케줄합니다.
        
        Args:
            keyword: 수집할 키워드 (기본값: 모든 키워드)
        """
        if keyword:
            schedule.every().hour.do(self.collect_news, keyword=keyword)
            print(f"⏰ 매시간 '{keyword}' 기사를 수집합니다.")
        else:
            schedule.every().hour.do(self.collect_all_news)
            print(f"⏰ 매시간 모든 기사를 수집합니다.")
    
    def schedule_interval(self, minutes: int = 30):
        """
        지정한 간격으로 기사를 수집하도록 스케줄합니다.
        
        Args:
            minutes: 수집 간격 (분)
        """
        schedule.every(minutes).minutes.do(self.collect_all_news)
        print(f"⏱️ {minutes}분마다 기사를 수집합니다.")
    
    def collect_news(self, keyword: str = None):
        """
        특정 키워드의 기사를 수집합니다.
        
        Args:
            keyword: 수집할 키워드
        """
        keyword = keyword or "뉴스"
        
        try:
            print(f"🔍 [{datetime.now().strftime('%H:%M:%S')}] '{keyword}' 기사 수집 중...")
            
            news_list = self.news_collector.get_news(keyword, max_results=5)
            
            if news_list:
                saved_count = self.database.save_articles(news_list, keyword)
                print(f"✅ {saved_count}개의 '{keyword}' 기사가 저장되었습니다.")
            else:
                print(f"⚠️ '{keyword}' 관련 기사를 찾을 수 없습니다.")
        
        except Exception as e:
            print(f"❌ 기사 수집 중 오류: {str(e)}")
    
    def collect_all_news(self):
        """모든 키워드의 기사를 수집합니다."""
        print(f"\n📰 [{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] 정기 기사 수집 시작")
        
        for keyword in self.keywords:
            self.collect_news(keyword)
        
        print(f"✨ 정기 기사 수집 완료\n")
    
    def start(self):
        """스케줄러를 시작합니다."""
        if self.is_running:
            print("⚠️ 스케줄러가 이미 실행 중입니다.")
            return
        
        self.is_running = True
        
        def run_scheduler():
            while self.is_running:
                schedule.run_pending()
                time.sleep(10)  # 10초마다 스케줄 확인
        
        self.scheduler_thread = threading.Thread(daemon=True, target=run_scheduler)
        self.scheduler_thread.start()
        print("🚀 스케줄러가 시작되었습니다.")
    
    def stop(self):
        """스케줄러를 중지합니다."""
        self.is_running = False
        print("⛔ 스케줄러가 중지되었습니다.")
    
    def get_next_runs(self) -> List[str]:
        """
        다음 실행 일정을 조회합니다.
        
        Returns:
            다음 실행 일정 리스트
        """
        return [str(job) for job in schedule.jobs]
