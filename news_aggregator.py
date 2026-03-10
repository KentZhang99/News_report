#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import requests
from datetime import datetime
import json
import os
import re
from bs4 import BeautifulSoup
import time
import feedparser
import random
from langdetect import detect, LangDetectException
from deep_translator import GoogleTranslator, exceptions
from docx import Document
from docx.shared import Pt, RGBColor, Inches
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn


class NewsAggregator:
    def __init__(self):
        self.ai_news = []
        self.investment_news = []
        self.all_news = []
        self.translator = GoogleTranslator(source='auto', target='zh-CN')

    def is_chinese(self, text):
        if not text or len(text.strip()) == 0:
            return True
        try:
            lang = detect(text)
            return lang == 'zh-cn' or lang == 'zh-tw'
        except LangDetectException:
            return False

    def translate_text(self, text):
        if not text or len(text.strip()) == 0:
            return text
        
        if self.is_chinese(text):
            return text
        
        try:
            max_length = 4500
            if len(text) > max_length:
                text = text[:max_length]
            
            translated = self.translator.translate(text)
            return translated
        except exceptions.TranslationNotFound:
            return text
        except Exception as e:
            print(f"⚠️  翻译失败: {e}")
            return text

    def clean_html(self, text):
        if not text:
            return ""
        soup = BeautifulSoup(text, "html.parser")
        return soup.get_text(separator=" ", strip=True)

    def get_mock_news(self):
        return [
            {
                'title': 'OpenAI发布GPT-5新版本，推理能力大幅提升',
                'snippet': 'OpenAI今日宣布推出GPT-5的最新迭代版本，在复杂推理、数学问题解决和代码生成方面取得显著进步。新版本在多项基准测试中表现出色，特别在科学研究和专业领域应用中展现出强大潜力。',
                'url': 'https://openai.com/blog/gpt5-update',
                'category': 'AI'
            },
            {
                'title': '中国AI芯片市场快速增长，国产替代加速',
                'snippet': '最新数据显示，2026年中国AI芯片市场规模同比增长超过60%。随着国内厂商技术突破和政策支持，国产AI芯片在数据中心和智能终端领域的渗透率持续提升，产业链自主可控能力显著增强。',
                'url': 'https://example.com/ai-chip-market',
                'category': 'AI'
            },
            {
                'title': '多模态AI技术在医疗影像诊断取得突破',
                'snippet': '国内研究团队开发的多模态AI系统在多种疾病早期诊断中表现优异，准确率超过资深放射科医生。该系统结合图像识别和自然语言处理技术，能够自动分析医学影像并生成详细诊断报告。',
                'url': 'https://example.com/ai-medical',
                'category': 'AI'
            },
            {
                'title': 'A股市场迎来开门红，科技板块领涨',
                'snippet': '2026年开年A股市场表现强劲，上证指数累计上涨超过8%。科技板块尤其是人工智能、半导体和新能源赛道成为市场热点，北向资金持续净流入，投资者信心显著提升。',
                'url': 'https://example.com/stock-market',
                'category': '投资'
            },
            {
                'title': '央行降准释放流动性，货币政策保持稳健',
                'snippet': '中国人民银行宣布下调金融机构存款准备金率0.5个百分点，释放长期资金约1万亿元。分析人士认为，此举有助于保持市场流动性合理充裕，支持实体经济发展，货币政策将继续保持稳健基调。',
                'url': 'https://example.com/monetary-policy',
                'category': '投资'
            }
        ]

    def search_with_duckduckgo_api(self, query, num_results=5):
        print(f"🔍 使用DuckDuckGo API搜索: {query}")
        try:
            from duckduckgo_search import DDGS
            results = []
            
            with DDGS() as ddgs:
                ddgs_results = ddgs.text(
                    query,
                    region='cn-zh',
                    safesearch='off',
                    timelimit='d',
                    max_results=num_results
                )
                
                for r in ddgs_results:
                    results.append({
                        'title': r.get('title', ''),
                        'snippet': r.get('body', ''),
                        'url': r.get('href', ''),
                        'category': query
                    })
            
            print(f"✅ DuckDuckGo API找到 {len(results)} 条新闻")
            return results
        except Exception as e:
            print(f"❌ DuckDuckGo API失败: {e}")
            return []

    def search_with_bing_rss(self, query, num_results=5):
        print(f"🔍 使用Bing RSS搜索: {query}")
        try:
            bing_url = f"https://www.bing.com/news/search?q={requests.utils.quote(query)}&format=RSS"
            feed = feedparser.parse(bing_url)
            results = []
            
            for entry in feed.entries[:num_results]:
                results.append({
                    'title': entry.get('title', ''),
                    'snippet': entry.get('summary', ''),
                    'url': entry.get('link', ''),
                    'category': query
                })
            
            print(f"✅ Bing RSS找到 {len(results)} 条新闻")
            return results
        except Exception as e:
            print(f"❌ Bing RSS失败: {e}")
            return []

    def search_with_chinese_news_rss(self, query, num_results=5):
        print(f"🔍 使用中文新闻RSS源搜索: {query}")
        
        rss_sources = [
            'https://rss.cnbeta.com/rss',
            'https://www.36kr.com/feed',
            'https://techcrunch.com/feed/',
        ]
        
        results = []
        
        for rss_url in rss_sources:
            try:
                feed = feedparser.parse(rss_url)
                
                for entry in feed.entries:
                    title = entry.get('title', '')
                    summary = entry.get('summary', entry.get('description', ''))
                    
                    query_keywords = query.lower().split()
                    title_lower = title.lower()
                    
                    if any(keyword in title_lower for keyword in query_keywords):
                        results.append({
                            'title': title,
                            'snippet': summary,
                            'url': entry.get('link', ''),
                            'category': query
                        })
                
                if len(results) >= num_results:
                    break
                    
            except Exception as e:
                continue
        
        results = results[:num_results]
        print(f"✅ 中文新闻RSS找到 {len(results)} 条新闻")
        return results

    def search_with_google_rss(self, query, num_results=5):
        print(f"🔍 使用Google News RSS搜索: {query}")
        try:
            google_url = f"https://news.google.com/rss/search?q={requests.utils.quote(query)}&hl=zh-CN&gl=CN&ceid=CN:zh-CN"
            feed = feedparser.parse(google_url)
            results = []
            
            for entry in feed.entries[:num_results]:
                results.append({
                    'title': entry.get('title', ''),
                    'snippet': entry.get('summary', ''),
                    'url': entry.get('link', ''),
                    'category': query
                })
            
            print(f"✅ Google News RSS找到 {len(results)} 条新闻")
            return results
        except Exception as e:
            print(f"❌ Google News RSS失败: {e}")
            return []

    def search_with_duckduckgo_html(self, query, num_results=5):
        print(f"🔍 使用DuckDuckGo HTML搜索: {query}")
        try:
            search_url = "https://duckduckgo.com/html/"
            headers = {
                "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
            }
            params = {
                "q": query,
                "kl": "cn-zh",
                "df": "d"
            }
            
            response = requests.get(search_url, headers=headers, params=params, timeout=15)
            response.raise_for_status()
            
            soup = BeautifulSoup(response.text, 'html.parser')
            results = []
            
            for result in soup.find_all('div', class_='result')[:num_results]:
                title_elem = result.find('a', class_='result__a')
                snippet_elem = result.find('a', class_='result__snippet')
                
                if title_elem and snippet_elem:
                    title = title_elem.get_text(strip=True)
                    snippet = snippet_elem.get_text(strip=True)
                    url = title_elem.get('href', '')
                    
                    results.append({
                        'title': title,
                        'snippet': snippet,
                        'url': url,
                        'category': query
                    })
            
            print(f"✅ DuckDuckGo HTML找到 {len(results)} 条新闻")
            return results
            
        except Exception as e:
            print(f"❌ DuckDuckGo HTML失败: {e}")
            return []

    def search_news(self, query, num_results=5):
        print(f"\n🔍 开始多源搜索: {query}")
        print("-" * 50)
        
        search_methods = [
            self.search_with_chinese_news_rss,
            self.search_with_duckduckgo_api,
            self.search_with_google_rss,
            self.search_with_bing_rss,
            self.search_with_duckduckgo_html
        ]
        
        results = []
        
        for method in search_methods:
            try:
                if len(results) >= num_results:
                    break
                    
                method_results = method(query, num_results - len(results))
                results.extend(method_results)
                
                if method_results:
                    time.sleep(1)
            except Exception as e:
                continue
        
        results = results[:num_results]
        
        if not results:
            print("⚠️  所有搜索源都失败了")
        
        return results

    def collect_news(self):
        print("=" * 50)
        print("📰 开始收集新闻...")
        print("=" * 50)
        
        self.ai_news = self.search_news("AI 人工智能 最新新闻 2026", 5)
        time.sleep(1)
        self.investment_news = self.search_news("投资 股票 金融 市场 最新新闻 2026", 5)
        
        self.all_news = self.ai_news + self.investment_news
        
        if self.all_news:
            random.shuffle(self.all_news)
        
        if not self.all_news:
            print("⚠️  网络搜索失败，使用模拟数据...")
            self.all_news = self.get_mock_news()
        
        print(f"\n📊 总共收集到 {len(self.all_news)} 条新闻")
        return self.all_news

    def summarize_news(self, news):
        title = news['title']
        snippet = news['snippet']
        
        snippet = self.clean_html(snippet)
        
        print(f"🔄 正在处理新闻: {title[:50]}...")
        
        if not self.is_chinese(title):
            print(f"  🌐 检测到外文标题，正在翻译...")
            title = self.translate_text(title)
        
        if not self.is_chinese(snippet):
            print(f"  🌐 检测到外文摘要，正在翻译...")
            snippet = self.translate_text(snippet)
        
        summary = snippet[:200] + "..." if len(snippet) > 200 else snippet
        
        category_text = str(news['category']).lower()
        title_text = title.lower()
        
        is_ai = any(keyword in category_text or keyword in title_text 
                   for keyword in ['ai', '人工智能', '智能', '机器学习', '深度学习'])
        category = "🤖 AI科技" if is_ai else "💰 投资金融"
        
        return {
            'title': title,
            'summary': summary,
            'url': news['url'],
            'category': category,
            'emoji': '🤖' if is_ai else '💰'
        }

    def select_top_news(self, num_news=5):
        if not self.all_news:
            self.collect_news()
        
        summarized = [self.summarize_news(news) for news in self.all_news]
        
        ai_news = [n for n in summarized if n['category'] == "🤖 AI科技"]
        investment_news = [n for n in summarized if n['category'] == "💰 投资金融"]
        
        num_ai = min(3, len(ai_news))
        num_invest = num_news - num_ai
        
        top_news = ai_news[:num_ai] + investment_news[:num_invest]
        return top_news[:num_news]

    def set_font(self, run, font_name, font_size, bold=False, color=None):
        run.font.name = font_name
        run._element.rPr.rFonts.set(qn('w:eastAsia'), font_name)
        run.font.size = Pt(font_size)
        run.font.bold = bold
        if color:
            run.font.color.rgb = RGBColor(*color)

    def generate_word(self, news_list, output_file="news_report.docx"):
        print(f"\n📝 正在生成 Word 文档: {output_file}")
        
        doc = Document()
        
        doc.styles['Normal'].font.name = '微软雅黑'
        doc.styles['Normal']._element.rPr.rFonts.set(qn('w:eastAsia'), '微软雅黑')
        
        title_para = doc.add_paragraph()
        title_para.alignment = WD_ALIGN_PARAGRAPH.CENTER
        title_run = title_para.add_run("✨ 每日精选热点 ✨")
        self.set_font(title_run, '微软雅黑', 22, bold=True, color=(255, 107, 157))
        
        subtitle_para = doc.add_paragraph()
        subtitle_para.alignment = WD_ALIGN_PARAGRAPH.CENTER
        subtitle_run = subtitle_para.add_run("AI科技 × 投资金融 · 一手资讯")
        self.set_font(subtitle_run, '微软雅黑', 12, color=(102, 102, 102))
        
        current_date = datetime.now().strftime("%Y年%m月%d日")
        date_para = doc.add_paragraph()
        date_para.alignment = WD_ALIGN_PARAGRAPH.CENTER
        date_run = date_para.add_run(f"📅 {current_date}")
        self.set_font(date_run, '微软雅黑', 11, color=(153, 153, 153))
        
        doc.add_paragraph()
        
        for idx, news in enumerate(news_list, 1):
            p = doc.add_paragraph()
            p.alignment = WD_ALIGN_PARAGRAPH.LEFT
            
            num_run = p.add_run(f"【{idx}】")
            self.set_font(num_run, '微软雅黑', 14, bold=True, color=(102, 126, 234))
            
            p.add_run("  ")
            
            category_run = p.add_run(f"{news['category']}")
            self.set_font(category_run, '微软雅黑', 11, bold=True, color=(255, 107, 157))
            
            title_p = doc.add_paragraph()
            title_p.paragraph_format.left_indent = Inches(0.3)
            title_run = title_p.add_run(f"{news['emoji']} {news['title']}")
            self.set_font(title_run, '微软雅黑', 14, bold=True, color=(51, 51, 51))
            
            summary_p = doc.add_paragraph()
            summary_p.paragraph_format.left_indent = Inches(0.3)
            summary_p.paragraph_format.line_spacing = 1.5
            summary_run = summary_p.add_run(news['summary'])
            self.set_font(summary_run, '微软雅黑', 11, color=(102, 102, 102))
            
            url_p = doc.add_paragraph()
            url_p.paragraph_format.left_indent = Inches(0.3)
            url_run = url_p.add_run(f"🔗 原文链接: {news['url']}")
            self.set_font(url_run, '微软雅黑', 10, color=(255, 107, 157))
            
            if idx < len(news_list):
                divider_p = doc.add_paragraph()
                divider_p.alignment = WD_ALIGN_PARAGRAPH.CENTER
                divider_run = divider_p.add_run("─" * 40)
                self.set_font(divider_run, '微软雅黑', 10, color=(255, 232, 236))
            
            doc.add_paragraph()
        
        tags_p = doc.add_paragraph()
        tags_p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        tags_text = "#AI热点  #投资资讯  #每日精选  #科技前沿"
        tags_run = tags_p.add_run(tags_text)
        self.set_font(tags_run, '微软雅黑', 11, color=(102, 102, 102))
        
        footer_p = doc.add_paragraph()
        footer_p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        footer_run = footer_p.add_run("💡 关注我 · 获取更多精彩内容")
        self.set_font(footer_run, '微软雅黑', 10, color=(153, 153, 153))
        
        doc.save(output_file)
        print(f"✅ Word 文档已生成: {output_file}")
        return output_file


def main():
    print("🚀 AI & 投资新闻聚合器启动！")
    print("=" * 50)
    
    aggregator = NewsAggregator()
    
    top_news = aggregator.select_top_news(10)
    
    if top_news:
        print("\n" + "=" * 50)
        print("📰 精选新闻:")
        print("=" * 50)
        for idx, news in enumerate(top_news, 1):
            print(f"\n{idx}. {news['category']}")
            print(f"   标题: {news['title']}")
            print(f"   摘要: {news['summary'][:50]}...")
        
        output_file = aggregator.generate_word(top_news,"news-report" + datetime.now().strftime("%Y-%m-%d-%H") + ".docx")
        aaasss   
        print("\n" + "=" * 50)
        print("🎉 任务完成！请打开 Word 文档查看")
        print("=" * 50)
    else:
        print("❌ 未能获取到新闻")


if __name__ == "__main__":
    main()
