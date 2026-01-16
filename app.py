"""
Streamlit 기반 AI 챗봇 애플리케이션
- GPT-4 nano를 이용한 대화
- Google News RSS 기반 뉴스 수집
- 환경 변수를 통한 API Key 관리
"""
import streamlit as st
from llm_handler import LLMHandler
from news_collector import NewsCollector
from news_handler import NewsHandler
from database import NewsDatabase
from news_scheduler import NewsScheduler
from datetime import datetime

# 페이지 설정
st.set_page_config(
    page_title="AI 챗봇",
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="expanded"
)

# 스타일 설정
st.markdown("""
    <style>
    .chat-message {
        padding: 12px;
        border-radius: 8px;
        margin-bottom: 10px;
        display: flex;
        flex-direction: column;
    }
    
    .user-message {
        background-color: #e3f2fd;
        margin-left: 20%;
    }
    
    .assistant-message {
        background-color: #f5f5f5;
        margin-right: 20%;
    }
    
    .timestamp {
        font-size: 0.75rem;
        color: #999;
        margin-top: 4px;
    }
    
    .context-info {
        font-size: 0.85rem;
        color: #666;
        margin-top: 8px;
        padding-top: 8px;
        border-top: 1px solid #ddd;
    }
    
    .main {
        padding-top: 2rem;
    }
    </style>
    """, unsafe_allow_html=True)

# 세션 상태 초기화
if "llm_handler" not in st.session_state:
    st.session_state.llm_handler = LLMHandler()

if "news_collector" not in st.session_state:
    st.session_state.news_collector = NewsCollector()

if "news_handler" not in st.session_state:
    st.session_state.news_handler = NewsHandler()

if "news_database" not in st.session_state:
    st.session_state.news_database = NewsDatabase()

if "news_scheduler" not in st.session_state:
    st.session_state.news_scheduler = NewsScheduler(keywords=["AI", "기술", "한국"])

if "messages" not in st.session_state:
    st.session_state.messages = []

if "system_prompt" not in st.session_state:
    st.session_state.system_prompt = "도움이 되는 AI 어시스턴트입니다."

if "last_message_id" not in st.session_state:
    st.session_state.last_message_id = None

if "news_summarizing" not in st.session_state:
    st.session_state.news_summarizing = False


def get_conversation_context() -> str:
    """현재 대화의 문맥 요약"""
    total_messages = len(st.session_state.messages)
    user_messages = sum(1 for m in st.session_state.messages if m.get("role") == "user")
    return f"대화: {total_messages}개 메시지, 사용자 입력: {user_messages}개"


def display_chat_history():
    """개선된 채팅 히스토리를 표시합니다."""
    for message in st.session_state.messages:
        role = message.get("role")
        content = message.get("content")
        timestamp = message.get("timestamp", "")
        is_news_response = message.get("is_news_response", False)
        
        with st.chat_message(role, avatar="👤" if role == "user" else ("📰" if is_news_response else "🤖")):
            st.markdown(content)
            if timestamp:
                st.caption(f"🕐 {timestamp}")


def main():
    """메인 애플리케이션"""
    
    # 헤더
    col1, col2 = st.columns([3, 1])
    with col1:
        st.title("🤖 AI 챗봇")
        st.markdown("**GPT-4 nano 기반 인공지능 어시스턴트**")
    
    with col2:
        st.metric("문맥 유지", get_conversation_context(), delta=None)
    
    st.markdown("---")
    
    # 사이드바
    with st.sidebar:
        st.header("⚙️ 설정")
        
        tab1, tab2, tab3 = st.tabs(["대화", "뉴스", "정보"])
        
        with tab1:
            st.subheader("시스템 프롬프트")
            st.session_state.system_prompt = st.text_area(
                "챗봇의 성격을 설정하세요:",
                value=st.session_state.system_prompt,
                height=100
            )
            
            col1, col2 = st.columns(2)
            with col1:
                if st.button("💬 새로운 대화"):
                    st.session_state.llm_handler.clear_history()
                    st.session_state.messages = []
                    st.success("대화가 초기화되었습니다!")
                    st.rerun()
            
            with col2:
                if st.button("📊 대화 통계"):
                    if st.session_state.messages:
                        total = len(st.session_state.messages)
                        user = sum(1 for m in st.session_state.messages if m.get("role") == "user")
                        assistant = total - user
                        
                        st.info(
                            f"**총 메시지**: {total}개\n\n"
                            f"**사용자 메시지**: {user}개\n\n"
                            f"**AI 응답**: {assistant}개"
                        )
                    else:
                        st.warning("아직 대화가 없습니다.")
        
        with tab2:
            st.subheader("📰 뉴스 검색")
            col_search, col_count = st.columns([3, 1])
            with col_search:
                news_query = st.text_input("뉴스 검색어를 입력하세요 (엔터로 검색):", key="news_query")
            with col_count:
                news_count = st.slider("뉴스 수:", 1, 10, 5)
            
            btn_col1, btn_col2 = st.columns(2)
            with btn_col1:
                search_button = st.button("🔍 뉴스 검색", use_container_width=True, key="btn_search")
            with btn_col2:
                saved_button = st.button("📚 저장된 기사", use_container_width=True, key="btn_saved")
            
            st.caption("💡 RSS와 크롤링 모두 검색합니다")
            
            # 엔터 또는 버튼으로 검색 자동 트리거
            auto_search = news_query and news_query != st.session_state.get("last_search_query", "")
            
            if search_button or auto_search:
                if news_query:
                    st.session_state.last_search_query = news_query
                    with st.spinner("뉴스를 검색 중입니다..."):
                        news_list = []
                        
                        # 1. RSS 검색
                        try:
                            rss_results = st.session_state.news_collector.get_news(
                                news_query, 
                                max_results=news_count
                            )
                            news_list.extend(rss_results)
                        except Exception as e:
                            print(f"RSS 검색 오류: {e}")
                        
                        # 2. 크롤링 (네이버, 연합, 매일경제 모두 시도)
                        try:
                            from playwright_crawler import PlaywrightCrawler
                            crawler = PlaywrightCrawler()
                            
                            # 각 소스에서 뉴스 수집 (병렬로 실행하면 더 빠름)
                            for source in ["naver", "yonhap", "daily"]:
                                try:
                                    crawler_results = crawler.get_news_sync(news_query, source, 2)
                                    news_list.extend(crawler_results)
                                except Exception as e:
                                    print(f"{source} 크롤링 오류: {e}")
                        except ImportError:
                            print("Playwright 미설치 - RSS 결과만 사용합니다")
                        except Exception as e:
                            print(f"크롤링 중 오류: {e}")
                        
                        # 중복 제거 (제목 기준)
                        seen_titles = set()
                        unique_news_list = []
                        for news in news_list:
                            if news['title'] not in seen_titles:
                                seen_titles.add(news['title'])
                                unique_news_list.append(news)
                        
                        # 요청한 개수만큼 제한
                        news_list = unique_news_list[:news_count]
                        
                        if news_list:
                            st.success(f"✅ {len(news_list)}개의 뉴스를 찾았습니다!")
                            # 데이터베이스에 저장
                            saved = st.session_state.news_database.save_articles(news_list, news_query)
                            st.info(f"💾 {saved}개 기사가 저장되었습니다.")
                            
                            # 뉴스를 카드 스타일로 표시
                            for i, news in enumerate(news_list, 1):
                                with st.container(border=True):
                                    col_title, col_source, col_date, col_link = st.columns([2, 1, 1, 0.8])
                                    with col_title:
                                        st.markdown(f"**{i}. {news['title']}**")
                                        # 소스 표시
                                        if "crawler" in news:
                                            crawler_label = {"rss": "📡 RSS", "naver": "🔵 네이버", "yonhap": "🔴 연합", "daily": "🟡 매일경제"}.get(news["crawler"], "")
                                            st.caption(f"{crawler_label}")

                                    with col_source:
                                        st.caption(f"📌 {news['source']}")
                                    with col_date:
                                        st.caption(f"📅 {news['published']}")
                                    with col_link:
                                        st.markdown(f"[📖 기사]({news['link']})")
                            
                            # AI에게 뉴스 요약 요청 (백그라운드에서만 실행)
                            with st.spinner("AI가 뉴스를 요약 중입니다..."):
                                # 더 간단한 포맷으로 뉴스 정보 전달
                                news_text = f"다음 {len(news_list)}개 뉴스에 대해 간단히 요약해줘:\n\n"
                                for i, news in enumerate(news_list, 1):
                                    news_text += f"{i}. {news['title']}\n"
                                
                                # 메시지에 추가하고 AI 응답 받기
                                st.session_state.llm_handler.add_message("user", news_text)
                                response = st.session_state.llm_handler.get_response(user_message=news_text)
                                
                                # 응답이 비어있는지 확인
                                if response and response.strip() and response != "안녕하세요! 무엇을 도와드릴까요?":
                                    # 요약이 있으면 링크와 함께 표시
                                    response_with_links = response + "\n\n---\n\n**📎 관련 기사 링크:**\n"
                                    for i, news in enumerate(news_list, 1):
                                        response_with_links += f"{i}. [{news['title'][:60]}...]({news['link']})\n"
                                else:
                                    # 요약이 없으면 기사 내용만 표시
                                    response_with_links = f"**📰 {news_query} 관련 {len(news_list)}개 기사**\n\n"
                                    for i, news in enumerate(news_list, 1):
                                        response_with_links += f"{i}. {news['title']}\n"
                                    response_with_links += "\n---\n\n**📎 관련 기사 링크:**\n"
                                    for i, news in enumerate(news_list, 1):
                                        response_with_links += f"{i}. [{news['title'][:60]}...]({news['link']})\n"
                                
                                # 대화 탭에만 표시하기 위해 메시지 추가 (왼쪽 탭에는 표시 X)
                                st.session_state.messages.append({
                                    "role": "user",
                                    "content": f"📰 [{news_query}] 뉴스 요약 요청",
                                    "timestamp": datetime.now()
                                })
                                st.session_state.messages.append({
                                    "role": "assistant",
                                    "content": response_with_links,
                                    "timestamp": datetime.now()
                                })
                            
                            st.success("✅ 뉴스가 검색되어 AI 요약이 대화탭에 추가되었습니다!")
                        else:
                            st.warning("검색 결과가 없습니다.")
                else:
                    st.warning("검색어를 입력하세요.")
            
            if saved_button:
                st.info("저장된 기사 목록을 보시려면 '정보' 탭을 클릭하세요.")
        
        with tab3:
            st.subheader("ℹ️ 앱 정보")
            st.info(
                "**AI 챗봇 v1.0**\n\n"
                "✅ GMS GPT-5 nano 기반\n"
                "✅ 문맥 유지 대화\n"
                "✅ Google News 통합\n"
                "✅ 기사 저장 기능\n"
                "✅ 환경 변수 기반 API 관리"
            )
            
            st.markdown("---")
            st.subheader("📋 주요 기능")
            st.markdown(
                "- 자연스러운 다국어 대화\n"
                "- 대화 히스토리 유지\n"
                "- 실시간 뉴스 검색\n"
                "- 기사 자동 저장\n"
                "- 시스템 프롬프트 커스터마이징"
            )
            
            st.markdown("---")
            st.subheader("� 토큰 사용량")
            
            # 토큰 사용량 표시
            last_tokens, total_tokens = st.session_state.llm_handler.get_token_usage()
            
            col_last, col_total = st.columns(2)
            with col_last:
                st.metric("💬 최근 요청", f"{last_tokens} tokens")
            with col_total:
                st.metric("📊 누적 사용량", f"{total_tokens} tokens")
            
            st.markdown("---")
            st.subheader("�📊 검색 통계")
            
            stats = st.session_state.news_database.get_search_statistics()
            
            col1, col2, col3 = st.columns(3)
            with col1:
                st.metric("💾 저장된 기사", stats["total_articles"])
            with col2:
                st.metric("🔍 검색 횟수", stats["total_searches"])
            with col3:
                st.metric("📈 평균 기사/검색", 
                         round(stats["total_articles"] / max(stats["total_searches"], 1), 1))
            
            if stats["top_keywords"]:
                st.markdown("**🔝 최다 검색 키워드**")
                for i, keyword_info in enumerate(stats["top_keywords"], 1):
                    st.write(f"{i}. {keyword_info['keyword']} - {keyword_info['count']}회")
            
            st.markdown("---")
            st.subheader("📚 저장된 기사 조회")
            
            recent_articles = st.session_state.news_database.get_recent_articles(limit=10)
            
            if recent_articles:
                st.success(f"✅ 총 {len(recent_articles)}개의 최근 기사")
                
                for i, article in enumerate(recent_articles, 1):
                    with st.expander(f"{i}. {article['title'][:60]}..."):
                        st.write(f"**검색어**: {article['keyword']}")
                        st.write(f"**출처**: {article['source']}")
                        st.write(f"**요약**: {article['summary']}")
                        st.write(f"**저장일시**: {article['saved_at']}")
                        st.markdown(f"[📖 기사 보기]({article['link']})")
            else:
                st.info("아직 저장된 기사가 없습니다. 뉴스를 검색해보세요!")
        
        
        st.markdown("---")
        if st.button("🗑️ 모든 대화 삭제"):
            st.session_state.llm_handler.clear_history()
            st.session_state.messages = []
            st.success("모든 대화가 삭제되었습니다!")
            st.rerun()
    
    # 메인 채팅 영역
    st.subheader("💬 대화")
    
    # 뉴스 요약 중일 때 로딩 표시
    if st.session_state.news_summarizing:
        st.spinner("📰 AI가 뉴스를 요약 중입니다...")
    
    # 채팅 히스토리 표시
    if st.session_state.messages:
        display_chat_history()
    else:
        st.info("👋 안녕하세요! 무엇을 도와드릴까요?")
    
    # 사용자 입력 (chat_input 사용 - 자동 초기화)
    user_input = st.chat_input("💬 메시지를 입력하세요:")
    
    if user_input:
        message_id = hash(user_input + str(len(st.session_state.messages)))
        
        if message_id != st.session_state.last_message_id:
            st.session_state.last_message_id = message_id
            
            # 사용자 메시지 저장
            timestamp = datetime.now().strftime("%H:%M:%S")
            st.session_state.llm_handler.add_message("user", user_input, timestamp)
            st.session_state.messages.append({
                "role": "user",
                "content": user_input,
                "timestamp": timestamp
            })
            
            # 기사 검색 요청 자동 감지 및 처리
            news_context = None
            with st.spinner("💭 생각 중입니다..."):
                try:
                    # 기사 검색 요청인지 확인
                    is_news_query, query = st.session_state.news_handler.detect_news_query(user_input)
                    print(f"[DEBUG] 기사 검색 감지: {is_news_query}, 쿼리: {query}")
                    
                    # 뉴스 기능 재활성화 (짧은 형태로)
                    if is_news_query:
                        # 기사 검색 수행
                        news_list = st.session_state.news_collector.get_news(query, max_results=2)
                        if news_list:
                            # 기사 제목만 간단하게 표시
                            news_titles = "\n".join([f"- {news['title'][:60]}" for news in news_list])
                            st.success(f"✅ {len(news_list)}개의 기사를 찾았습니다:\n{news_titles}")
                        else:
                            # 기사를 찾지 못했을 때만 경고 표시
                            st.warning(f"'{query}'에 관한 기사를 찾을 수 없습니다.")
                    
                    # AI 응답 생성 (뉴스 컨텍스트 제외 - 토큰 문제 때문)
                    print(f"[DEBUG] API 호출 중... 입력: {user_input}")
                    response = st.session_state.llm_handler.get_response(
                        user_message=user_input,
                        system_prompt=st.session_state.system_prompt,
                        news_context=None
                    )
                    print(f"[DEBUG] API 응답 받음: {response[:100]}")
                    
                    response_timestamp = datetime.now().strftime("%H:%M:%S")
                    
                    st.session_state.messages.append({
                        "role": "assistant",
                        "content": response,
                        "timestamp": response_timestamp,
                        "is_news_response": is_news_query
                    })
                    print(f"[DEBUG] 메시지 저장 완료")
                
                except Exception as e:
                    error_msg = f"⚠️ 오류 발생: {str(e)}"
                    print(f"[ERROR] {error_msg}")
                    st.error(error_msg)
                    st.session_state.messages.append({
                        "role": "assistant",
                        "content": error_msg,
                        "timestamp": datetime.now().strftime("%H:%M:%S"),
                        "is_news_response": False
                    })
            
            st.rerun()


if __name__ == "__main__":
    main()
