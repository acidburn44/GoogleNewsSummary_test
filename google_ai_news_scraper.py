#!/usr/bin/env python3
"""
Google AI News Scraper
구글에서 AI 뉴스를 검색하고 상위 5개 기사를 Markdown 파일로 저장하는 스크립트
"""

import requests
from bs4 import BeautifulSoup
import time
import random
from urllib.parse import quote_plus, urljoin
import os
from datetime import datetime
import json
import re
import markdown
from io import StringIO
import google.generativeai as genai

class GoogleNewsScraperAI:
    def __init__(self, gemini_api_key=None):
        # User-Agent 헤더 설정 (봇 차단 방지)
        self.headers = {
            'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
        }
        self.session = requests.Session()
        self.session.headers.update(self.headers)
        
        # Gemini API 설정
        if gemini_api_key:
            genai.configure(api_key=gemini_api_key)
        else:
            # 환경변수에서 API 키 가져오기
            api_key = os.getenv('GEMINI_API_KEY')
            if api_key:
                genai.configure(api_key=api_key)
        
        # Gemini 모델 초기화
        try:
            self.model = genai.GenerativeModel('gemini-1.5-flash')
        except Exception:
            self.model = None

    def search_google_news(self, query="AI", num_results=5):
        """
        구글 뉴스에서 AI 관련 기사를 검색합니다.
        
        Args:
            query (str): 검색 키워드 (기본값: "AI")
            num_results (int): 가져올 기사 수 (기본값: 5)
            
        Returns:
            list: 뉴스 기사 정보가 담긴 딕셔너리 리스트
        """
        print(f"구글 뉴스에서 '{query}' 검색 중...")
        
        # 구글 뉴스 검색 URL 생성
        encoded_query = quote_plus(query)
        search_url = f"https://news.google.com/search?q={encoded_query}&hl=ko&gl=KR&ceid=KR:ko"
        
        try:
            # 요청 보내기
            response = self.session.get(search_url, timeout=10)
            response.raise_for_status()
            
            # BeautifulSoup으로 HTML 파싱
            soup = BeautifulSoup(response.content, 'html.parser')
            
            # 뉴스 기사 찾기
            articles = []
            article_elements = soup.find_all('article')
            
            print(f"총 {len(article_elements)}개의 기사를 찾았습니다.")
            
            for i, article in enumerate(article_elements[:num_results]):
                try:
                    # 제목 추출
                    title_element = article.find('a', class_='JtKRv')
                    if not title_element:
                        title_element = article.find('h3')
                    
                    if title_element:
                        title = title_element.get_text(strip=True)
                        
                        # URL 추출 (구글 뉴스의 상대 링크를 절대 링크로 변환)
                        link = title_element.get('href', '')
                        if link.startswith('./'):
                            link = f"https://news.google.com{link[1:]}"
                        elif link.startswith('/'):
                            link = f"https://news.google.com{link}"
                        
                        # 발행 시간 추출
                        time_element = article.find('time')
                        publish_time = time_element.get('datetime', '') if time_element else ''
                        
                        # 출처 추출
                        source_element = article.find('div', class_='vr1PYe')
                        source = source_element.get_text(strip=True) if source_element else ''
                        
                        article_info = {
                            'title': title,
                            'url': link,
                            'source': source,
                            'publish_time': publish_time,
                            'rank': i + 1,
                            'content': '',  # 기사 본문 (나중에 추출)
                            'summary': ''   # GPT 요약 (나중에 생성)
                        }
                        
                        articles.append(article_info)
                        print(f"{i+1}. {title}")
                        
                except Exception as e:
                    print(f"기사 {i+1} 파싱 중 오류 발생: {e}")
                    continue
                
                # 요청 간격 조절 (서버 부하 방지)
                time.sleep(random.uniform(0.5, 1.5))
            
            return articles
            
        except requests.exceptions.RequestException as e:
            print(f"네트워크 오류 발생: {e}")
            return []
        except Exception as e:
            print(f"예상치 못한 오류 발생: {e}")
            return []

    def extract_article_content(self, article_url):
        """
        기사 URL에서 본문 내용을 추출합니다.
        
        Args:
            article_url (str): 기사 URL
            
        Returns:
            str: 추출된 기사 본문
        """
        try:
            # 구글 뉴스 리다이렉트 URL 처리
            if 'news.google.com' in article_url:
                response = self.session.get(article_url, timeout=10, allow_redirects=True)
                # 실제 기사 URL로 리다이렉트
                actual_url = response.url
            else:
                actual_url = article_url
            
            # 실제 기사 페이지 요청
            response = self.session.get(actual_url, timeout=10)
            response.raise_for_status()
            
            soup = BeautifulSoup(response.content, 'html.parser')
            
            # 일반적인 기사 본문 태그들 시도
            content_selectors = [
                'article p',
                '.article-content p',
                '.content p',
                '.post-content p',
                '.entry-content p',
                'div[class*="content"] p',
                'div[class*="article"] p',
                '.news-content p',
                'main p'
            ]
            
            content = ""
            for selector in content_selectors:
                paragraphs = soup.select(selector)
                if paragraphs and len(paragraphs) > 2:  # 충분한 내용이 있는 경우
                    content = ' '.join([p.get_text(strip=True) for p in paragraphs[:10]])  # 처음 10개 문단
                    if len(content) > 200:  # 최소 200자 이상
                        break
            
            # 내용이 부족한 경우 대안 시도
            if len(content) < 200:
                # 모든 p 태그 시도
                all_paragraphs = soup.find_all('p')
                content = ' '.join([p.get_text(strip=True) for p in all_paragraphs[:15]])
            
            return content[:2000] if content else ""  # 최대 2000자로 제한
            
        except Exception as e:
            print(f"기사 본문 추출 중 오류 발생: {e}")
            return ""

    def summarize_with_gemini(self, title, content):
        """
        Gemini를 사용하여 기사를 요약합니다.
        
        Args:
            title (str): 기사 제목
            content (str): 기사 본문
            
        Returns:
            str: 요약된 내용
        """
        if not self.model:
            return "Gemini API 키가 설정되지 않았습니다."
        
        if not content or len(content) < 50:
            return "기사 본문을 추출할 수 없어 요약을 생성할 수 없습니다."
        
        try:
            # Gemini를 사용하여 요약 생성
            prompt = f"""
다음 뉴스 기사를 핵심 사항 위주로 요약해주세요. 
한국어로 3-4문장 내외의 간결하고 명확한 요약을 제공해주세요. 
주요 사실과 핵심 내용만 포함하세요.

제목: {title}

본문: {content}

요약:"""

            response = self.model.generate_content(
                prompt,
                generation_config=genai.types.GenerationConfig(
                    max_output_tokens=200,
                    temperature=0.3,
                )
            )
            
            summary = response.text.strip()
            return summary
            
        except Exception as e:
            print(f"Gemini 요약 생성 중 오류 발생: {e}")
            return f"요약 생성 실패: {str(e)}"

    def summarize_title_only(self, title):
        """
        기사 제목만으로 Gemini를 사용하여 간단한 분석을 제공합니다.
        
        Args:
            title (str): 기사 제목
            
        Returns:
            str: 제목 기반 분석 내용
        """
        if not self.model:
            return "Gemini API 키가 설정되지 않았습니다."
        
        try:
            prompt = f"""
다음 뉴스 기사 제목을 분석하여 핵심 내용과 의미를 설명해주세요.
한국어로 2-3문장으로 간결하게 요약해주세요.

기사 제목: {title}

분석:"""

            response = self.model.generate_content(
                prompt,
                generation_config=genai.types.GenerationConfig(
                    max_output_tokens=150,
                    temperature=0.4,
                )
            )
            
            analysis = response.text.strip()
            return f"📰 {analysis}"
            
        except Exception as e:
            print(f"제목 기반 분석 생성 중 오류 발생: {e}")
            return f"제목 기반 분석 생성 실패: {str(e)}"

    def process_articles_with_summary(self, articles):
        """
        기사들의 본문을 추출하고 Gemini로 요약을 생성합니다.
        
        Args:
            articles (list): 기사 정보 리스트
            
        Returns:
            list: 요약이 추가된 기사 정보 리스트
        """
        print("\n📄 기사 본문 추출 및 요약 생성 중...")
        
        for i, article in enumerate(articles):
            print(f"\n{i+1}/{len(articles)}: {article['title'][:50]}...")
            
            # 기사 본문 추출
            print("  📖 본문 추출 중...")
            content = self.extract_article_content(article['url'])
            article['content'] = content
            
            if content:
                print(f"  ✅ 본문 추출 완료 ({len(content)}자)")
                
                # Gemini로 요약 생성
                print("  🤖 Gemini 요약 생성 중...")
                summary = self.summarize_with_gemini(article['title'], content)
                article['summary'] = summary
                print("  ✅ 요약 생성 완료")
            else:
                print("  ❌ 본문 추출 실패")
                print("  🤖 제목 기반 Gemini 요약 생성 중...")
                # 본문이 없을 때는 제목만으로 간단한 분석 제공
                summary = self.summarize_title_only(article['title'])
                article['summary'] = summary
                print("  ✅ 제목 기반 요약 생성 완료")
            
            # API 요청 간격 조절
            time.sleep(2)
        
        return articles

    def save_to_markdown(self, articles, filename=None):
        """
        기사 정보를 Markdown 파일로 저장합니다.
        
        Args:
            articles (list): 기사 정보 리스트
            filename (str): 저장할 파일명 (기본값: 자동 생성)
        """
        if not articles:
            print("저장할 기사가 없습니다.")
            return
        
        # 파일명 생성 (기본값)
        if not filename:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"ai_news_{timestamp}.md"
        
        # Markdown 내용 생성
        markdown_content = []
        markdown_content.append("# AI 관련 뉴스 기사")
        markdown_content.append("")
        markdown_content.append(f"검색 일시: {datetime.now().strftime('%Y년 %m월 %d일 %H시 %M분')}")
        markdown_content.append(f"총 {len(articles)}개 기사")
        markdown_content.append("")
        markdown_content.append("---")
        markdown_content.append("")
        
        for article in articles:
            markdown_content.append(f"## {article['rank']}. {article['title']}")
            markdown_content.append("")
            markdown_content.append(f"**출처:** {article['source']}")
            if article['publish_time']:
                markdown_content.append(f"**발행시간:** {article['publish_time']}")
            markdown_content.append(f"**URL:** [{article['title']}]({article['url']})")
            markdown_content.append("")
            
            # 요약 내용 추가
            if article.get('summary'):
                markdown_content.append("### 📝 핵심 요약")
                markdown_content.append("")
                markdown_content.append(article['summary'])
                markdown_content.append("")
            
            markdown_content.append("---")
            markdown_content.append("")
        
        # 파일 저장
        try:
            with open(filename, 'w', encoding='utf-8') as f:
                f.write('\n'.join(markdown_content))
            
            print(f"✅ Markdown 파일이 성공적으로 저장되었습니다: {filename}")
            print(f"📁 파일 경로: {os.path.abspath(filename)}")
            
        except Exception as e:
            print(f"❌ 파일 저장 중 오류 발생: {e}")

    def convert_to_html(self, markdown_file, html_file=None):
        """
        Markdown 파일을 HTML로 변환합니다. (PDF 변환 대안)
        
        Args:
            markdown_file (str): Markdown 파일 경로
            html_file (str): HTML 파일 경로 (기본값: 자동 생성)
        """
        if not html_file:
            # HTML 파일명 자동 생성
            base_name = os.path.splitext(markdown_file)[0]
            html_file = f"{base_name}.html"
        
        try:
            print(f"📄 HTML 변환 중: {markdown_file} → {html_file}")
            
            # Markdown 파일 읽기
            with open(markdown_file, 'r', encoding='utf-8') as f:
                markdown_content = f.read()
            
            # Markdown을 HTML로 변환
            html_content = markdown.markdown(
                markdown_content,
                extensions=['tables', 'fenced_code', 'toc']
            )
            
            # CSS 스타일 정의
            css_style = """
            body {
                font-family: 'Apple SD Gothic Neo', 'Malgun Gothic', '-apple-system', 'BlinkMacSystemFont', sans-serif;
                line-height: 1.6;
                color: #333;
                font-size: 14px;
                margin: 0;
                padding: 40px;
                max-width: 900px;
                margin: 0 auto;
                background-color: #f8f9fa;
            }
            
            .container {
                background-color: white;
                padding: 40px;
                border-radius: 10px;
                box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);
            }
            
            .header {
                text-align: center;
                margin-bottom: 40px;
                padding-bottom: 20px;
                border-bottom: 2px solid #e9ecef;
            }
            
            .header h1 {
                color: #2c3e50;
                font-size: 28px;
                margin-bottom: 10px;
                font-weight: 700;
            }
            
            .header .date {
                color: #6c757d;
                font-size: 12px;
                font-style: italic;
            }
            
            h1 {
                color: #2c3e50;
                border-bottom: 3px solid #3498db;
                padding-bottom: 10px;
                font-size: 24px;
                margin-bottom: 30px;
                margin-top: 40px;
            }
            
            h2 {
                color: #34495e;
                border-left: 4px solid #3498db;
                padding-left: 15px;
                margin-top: 35px;
                margin-bottom: 15px;
                font-size: 18px;
                background-color: #f8f9fa;
                padding: 15px;
                border-radius: 5px;
            }
            
            h3 {
                color: #2980b9;
                font-size: 16px;
                margin-top: 25px;
                margin-bottom: 15px;
                display: flex;
                align-items: center;
            }
            
            h3:before {
                content: "📝";
                margin-right: 8px;
            }
            
            p {
                margin-bottom: 15px;
                text-align: justify;
                line-height: 1.7;
            }
            
            strong {
                color: #2c3e50;
                font-weight: 600;
            }
            
            a {
                color: #3498db;
                text-decoration: none;
                border-bottom: 1px solid transparent;
                transition: border-bottom 0.3s ease;
            }
            
            a:hover {
                border-bottom: 1px solid #3498db;
            }
            
            hr {
                border: none;
                height: 2px;
                background: linear-gradient(to right, #3498db, #e9ecef);
                margin: 30px 0;
                border-radius: 1px;
            }
            
            .article {
                margin-bottom: 40px;
                padding: 20px;
                border: 1px solid #e9ecef;
                border-radius: 8px;
                background-color: #fdfdfd;
            }
            
            .meta-info {
                background-color: #f1f3f4;
                padding: 12px;
                border-radius: 6px;
                margin-bottom: 15px;
                font-size: 12px;
                color: #5f6368;
            }
            
            .summary {
                background-color: #e8f5e8;
                border-left: 4px solid #28a745;
                padding: 20px;
                margin: 20px 0;
                border-radius: 5px;
                font-style: italic;
            }
            
            @media print {
                body { background-color: white; }
                .container { box-shadow: none; }
                a { color: #333 !important; }
            }
            
            @media (max-width: 768px) {
                body { padding: 20px; }
                .container { padding: 20px; }
                h1 { font-size: 20px; }
                h2 { font-size: 16px; }
            }
            """
            
            # HTML 문서 완성
            full_html = f"""
            <!DOCTYPE html>
            <html lang="ko">
            <head>
                <meta charset="UTF-8">
                <meta name="viewport" content="width=device-width, initial-scale=1.0">
                <title>AI 뉴스 리포트</title>
                <style>{css_style}</style>
            </head>
            <body>
                <div class="container">
                    <div class="header">
                        <h1>🤖 AI 뉴스 리포트</h1>
                        <div class="date">생성일시: {datetime.now().strftime('%Y년 %m월 %d일 %H시 %M분')}</div>
                    </div>
                    {html_content}
                    <div style="text-align: center; margin-top: 40px; padding-top: 20px; border-top: 1px solid #e9ecef; color: #6c757d; font-size: 12px;">
                        <p>🤖 Google AI News Scraper로 생성됨</p>
                    </div>
                </div>
            </body>
            </html>
            """
            
            # HTML 파일 저장
            with open(html_file, 'w', encoding='utf-8') as f:
                f.write(full_html)
            
            print(f"✅ HTML 변환 완료: {html_file}")
            print(f"📁 HTML 파일 경로: {os.path.abspath(html_file)}")
            print("💡 브라우저에서 열어서 '인쇄 → PDF로 저장'으로 PDF 파일을 만들 수 있습니다.")
            
        except Exception as e:
            print(f"❌ HTML 변환 중 오류 발생: {e}")

def main():
    """메인 실행 함수"""
    print("🤖 Google AI News Scraper with Gemini Summary 시작")
    print("=" * 60)
    
    # Gemini API 키 확인
    api_key = os.getenv('GEMINI_API_KEY')
    if not api_key:
        print("⚠️  Gemini API 키가 설정되지 않았습니다.")
        print("환경변수 GEMINI_API_KEY를 설정하거나, 코드에서 직접 설정해주세요.")
        print("요약 기능 없이 기본 스크래핑만 진행합니다.\n")
    else:
        print("✅ Gemini API 키가 설정되었습니다.\n")
    
    # 스크래퍼 인스턴스 생성
    scraper = GoogleNewsScraperAI()
    
    # AI 뉴스 검색 (상위 5개)
    articles = scraper.search_google_news(query="AI", num_results=5)
    
    if articles:
        # 기사 본문 추출 및 GPT 요약 생성 (API 키가 있는 경우에만)
        if api_key:
            articles = scraper.process_articles_with_summary(articles)
        
        print("\n📝 Markdown 파일로 저장 중...")
        # Markdown 파일명 생성
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        markdown_filename = f"ai_news_{timestamp}.md"
        
        scraper.save_to_markdown(articles, markdown_filename)
        
        # HTML 변환
        print("\n📄 HTML 파일로 변환 중...")
        scraper.convert_to_html(markdown_filename)
        
        # PDF 변환
        print("\n📄 PDF 파일로 변환 중...")
        html_filename = markdown_filename.replace('.md', '.html')
        pdf_filename = markdown_filename.replace('.md', '.pdf')
        
        try:
            import subprocess
            result = subprocess.run([
                'python3', 'html_to_pdf.py', html_filename
            ], capture_output=True, text=True)
            
            if result.returncode == 0:
                print(f"✅ PDF 변환 완료: {pdf_filename}")
                print(f"📁 PDF 파일 경로: {os.path.abspath(pdf_filename)}")
            else:
                print(f"❌ PDF 변환 실패: {result.stderr}")
        except Exception as e:
            print(f"❌ PDF 변환 중 오류 발생: {e}")
        
        print("\n✨ 작업 완료!")
        print("📋 생성된 파일:")
        print(f"  📝 Markdown: {markdown_filename}")
        print(f"  🌐 HTML: {html_filename}")
        print(f"  📄 PDF: {pdf_filename}")
        print("  🎯 PDF 파일이 메인 결과물입니다!")
    else:
        print("\n❌ 기사를 가져오지 못했습니다.")

if __name__ == "__main__":
    main()
