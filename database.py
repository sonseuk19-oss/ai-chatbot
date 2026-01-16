"""
기사 저장 및 관리 데이터베이스 모듈
"""
import sqlite3
from datetime import datetime
from typing import List, Dict, Optional
from pathlib import Path


class NewsDatabase:
    """기사 정보를 SQLite에 저장하고 관리합니다."""
    
    def __init__(self, db_path: str = "news_data.db"):
        """
        Args:
            db_path: 데이터베이스 파일 경로
        """
        self.db_path = db_path
        self.init_database()
    
    def init_database(self):
        """데이터베이스 초기화 및 테이블 생성"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # 기사 테이블
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS articles (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                link TEXT UNIQUE NOT NULL,
                source TEXT,
                published TEXT,
                summary TEXT,
                search_keyword TEXT,
                saved_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        
        # 검색 히스토리 테이블
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS search_history (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                keyword TEXT NOT NULL,
                result_count INTEGER,
                searched_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        
        conn.commit()
        conn.close()
    
    def save_articles(self, articles: List[Dict], keyword: str) -> int:
        """
        기사들을 데이터베이스에 저장합니다.
        
        Args:
            articles: 기사 정보 리스트
            keyword: 검색 키워드
            
        Returns:
            저장된 기사 수
        """
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        saved_count = 0
        for article in articles:
            try:
                cursor.execute("""
                    INSERT INTO articles 
                    (title, link, source, published, summary, search_keyword)
                    VALUES (?, ?, ?, ?, ?, ?)
                """, (
                    article.get("title"),
                    article.get("link"),
                    article.get("source"),
                    article.get("published"),
                    article.get("summary"),
                    keyword
                ))
                saved_count += 1
            except sqlite3.IntegrityError:
                # 중복된 링크는 무시
                continue
        
        # 검색 히스토리 저장
        cursor.execute("""
            INSERT INTO search_history (keyword, result_count)
            VALUES (?, ?)
        """, (keyword, saved_count))
        
        conn.commit()
        conn.close()
        
        return saved_count
    
    def get_articles_by_keyword(self, keyword: str, limit: int = 10) -> List[Dict]:
        """
        특정 키워드로 저장된 기사들을 조회합니다.
        
        Args:
            keyword: 검색 키워드
            limit: 최대 조회 수
            
        Returns:
            기사 정보 리스트
        """
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute("""
            SELECT title, link, source, published, summary, saved_at
            FROM articles
            WHERE search_keyword = ?
            ORDER BY saved_at DESC
            LIMIT ?
        """, (keyword, limit))
        
        columns = ["title", "link", "source", "published", "summary", "saved_at"]
        articles = [dict(zip(columns, row)) for row in cursor.fetchall()]
        
        conn.close()
        
        return articles
    
    def get_recent_articles(self, limit: int = 20) -> List[Dict]:
        """
        최근 저장된 기사들을 조회합니다.
        
        Args:
            limit: 최대 조회 수
            
        Returns:
            기사 정보 리스트
        """
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute("""
            SELECT title, link, source, published, summary, search_keyword, saved_at
            FROM articles
            ORDER BY saved_at DESC
            LIMIT ?
        """, (limit,))
        
        columns = ["title", "link", "source", "published", "summary", "keyword", "saved_at"]
        articles = [dict(zip(columns, row)) for row in cursor.fetchall()]
        
        conn.close()
        
        return articles
    
    def get_search_statistics(self) -> Dict:
        """
        검색 통계를 조회합니다.
        
        Returns:
            검색 통계 정보
        """
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # 총 기사 수
        cursor.execute("SELECT COUNT(*) FROM articles")
        total_articles = cursor.fetchone()[0]
        
        # 총 검색 수
        cursor.execute("SELECT COUNT(*) FROM search_history")
        total_searches = cursor.fetchone()[0]
        
        # 최다 검색 키워드
        cursor.execute("""
            SELECT keyword, COUNT(*) as count
            FROM search_history
            GROUP BY keyword
            ORDER BY count DESC
            LIMIT 5
        """)
        top_keywords = [{"keyword": row[0], "count": row[1]} for row in cursor.fetchall()]
        
        conn.close()
        
        return {
            "total_articles": total_articles,
            "total_searches": total_searches,
            "top_keywords": top_keywords
        }
    
    def delete_old_articles(self, days: int = 30) -> int:
        """
        오래된 기사들을 삭제합니다.
        
        Args:
            days: 몇 일 이상 된 기사를 삭제할지
            
        Returns:
            삭제된 기사 수
        """
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute(f"""
            DELETE FROM articles
            WHERE datetime(saved_at) < datetime('now', '-{days} days')
        """)
        
        deleted_count = cursor.rowcount
        conn.commit()
        conn.close()
        
        return deleted_count
