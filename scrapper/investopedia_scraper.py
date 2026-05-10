#!/usr/bin/env python3
"""
Investopedia Article Scraper
Downloads articles from Personal Finance, Economy, and Investing sections
Saves as clean text files for RAG pipeline

Usage:
    python investopedia_scraper.py --max-articles 50
"""

import requests
from bs4 import BeautifulSoup
from urllib.parse import urljoin, urlparse
import os
import time
import re
import argparse
from pathlib import Path
import json

class InvestopediaScraper:
    def __init__(self, output_dir="data/raw", delay=2):
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)
        self.delay = delay  # Seconds between requests (be polite!)
        self.headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
        }
        self.downloaded_urls = set()
        self.metadata = []
        
    def sanitize_filename(self, title):
        """Convert article title to valid filename"""
        # Remove special characters
        filename = re.sub(r'[^\w\s-]', '', title)
        # Replace spaces with underscores
        filename = re.sub(r'[\s]+', '_', filename)
        # Limit length
        filename = filename[:100]
        return filename.lower()
    
    def extract_article_links(self, category_url, max_links=None):
        """Extract article links from a category page"""
        print(f"\n📂 Scraping category: {category_url}")
        
        try:
            response = requests.get(category_url, headers=self.headers, timeout=30)
            response.raise_for_status()
            soup = BeautifulSoup(response.content, 'html.parser')
            
            links = []
            
            # Find all article links
            # Investopedia uses various link patterns, we'll be comprehensive
            for link in soup.find_all('a', href=True):
                href = link['href']
                full_url = urljoin(category_url, href)
                
                # Filter for article URLs (typically contain /terms/, /articles/, or topic pages)
                if 'investopedia.com' in full_url and full_url not in self.downloaded_urls:
                    # Exclude navigation, external, and non-article links
                    if any(exclude in full_url for exclude in [
                        '/search/', '/newsletter', '/authors/', '/legal/',
                        'facebook.com', 'twitter.com', 'linkedin.com',
                        '.pdf', '.jpg', '.png', '#'
                    ]):
                        continue
                    
                    # Include article-like URLs
                    if any(include in full_url for include in [
                        '/terms/', '/articles/', '/ask/', '/financial-edge/',
                        '/personal-finance/', '/economy/', '/investing/',
                        '/how-to-', '/what-is-', '/guide-'
                    ]):
                        if full_url not in links:
                            links.append(full_url)
            
            # Also look for links in specific sections
            article_containers = soup.find_all(['div', 'article', 'section'], 
                                              class_=re.compile('card|article|list-item|content'))
            
            for container in article_containers:
                for link in container.find_all('a', href=True):
                    href = link['href']
                    full_url = urljoin(category_url, href)
                    
                    if 'investopedia.com' in full_url and full_url not in links and full_url not in self.downloaded_urls:
                        if '/terms/' in full_url or '/articles/' in full_url:
                            links.append(full_url)
            
            # Remove duplicates and limit
            links = list(dict.fromkeys(links))
            
            if max_links:
                links = links[:max_links]
            
            print(f"  ✓ Found {len(links)} article links")
            return links
            
        except Exception as e:
            print(f"  ✗ Error scraping category: {e}")
            return []
    
    def extract_article_content(self, url):
        """Extract clean article content from URL"""
        try:
            response = requests.get(url, headers=self.headers, timeout=30)
            response.raise_for_status()
            soup = BeautifulSoup(response.content, 'html.parser')
            
            # Extract title
            title = None
            title_tag = soup.find('h1')
            if title_tag:
                title = title_tag.get_text(strip=True)
            
            if not title:
                title = soup.find('title')
                if title:
                    title = title.get_text(strip=True).replace(' - Investopedia', '')
            
            # Extract main content
            content_parts = []
            
            # Look for main article body (Investopedia uses various structures)
            article_body = (
                soup.find('article') or 
                soup.find('div', {'id': 'article-body_1-0'}) or
                soup.find('div', class_=re.compile('article-body|article-content|mntl-sc-page'))
            )
            
            if article_body:
                # Remove unwanted elements
                for element in article_body.find_all(['script', 'style', 'nav', 'aside', 'footer', 'header']):
                    element.decompose()
                
                # Remove ads and related content
                for element in article_body.find_all(class_=re.compile('ad|advertisement|promo|newsletter|related')):
                    element.decompose()
                
                # Extract paragraphs
                for p in article_body.find_all(['p', 'h2', 'h3', 'li']):
                    text = p.get_text(strip=True)
                    if text and len(text) > 20:  # Filter out very short snippets
                        content_parts.append(text)
            
            # Fallback: get all paragraphs if article body not found
            if not content_parts:
                for p in soup.find_all('p'):
                    text = p.get_text(strip=True)
                    if text and len(text) > 30:
                        content_parts.append(text)
            
            content = '\n\n'.join(content_parts)
            
            # Extract metadata
            metadata = {
                'url': url,
                'title': title,
                'word_count': len(content.split()),
                'char_count': len(content)
            }
            
            # Try to extract publish date
            date_tag = soup.find('time') or soup.find(class_=re.compile('date|published'))
            if date_tag:
                metadata['published_date'] = date_tag.get('datetime') or date_tag.get_text(strip=True)
            
            return title, content, metadata
            
        except Exception as e:
            print(f"    ✗ Error extracting content: {e}")
            return None, None, None
    
    def save_article(self, title, content, metadata):
        """Save article to text file"""
        if not content or len(content) < 200:
            print(f"    ⚠ Skipping (content too short)")
            return False
        
        filename = self.sanitize_filename(title) + '.txt'
        filepath = self.output_dir / filename
        
        # Avoid overwriting
        counter = 1
        while filepath.exists():
            filename = f"{self.sanitize_filename(title)}_{counter}.txt"
            filepath = self.output_dir / filename
            counter += 1
        
        try:
            with open(filepath, 'w', encoding='utf-8') as f:
                f.write(f"Title: {title}\n")
                f.write(f"Source: {metadata['url']}\n")
                if 'published_date' in metadata:
                    f.write(f"Published: {metadata['published_date']}\n")
                f.write(f"\n{'='*80}\n\n")
                f.write(content)
            
            metadata['filename'] = filename
            self.metadata.append(metadata)
            
            return True
        except Exception as e:
            print(f"    ✗ Error saving file: {e}")
            return False
    
    def scrape_articles(self, article_urls, max_articles=None):
        """Download and save articles from list of URLs"""
        total = len(article_urls)
        if max_articles:
            total = min(total, max_articles)
            article_urls = article_urls[:max_articles]
        
        print(f"\n📥 Downloading {total} articles...\n")
        
        success_count = 0
        
        for i, url in enumerate(article_urls, 1):
            if url in self.downloaded_urls:
                continue
            
            print(f"[{i}/{total}] {url}")
            
            title, content, metadata = self.extract_article_content(url)
            
            if title and content:
                if self.save_article(title, content, metadata):
                    print(f"  ✓ Saved: {title[:60]}...")
                    success_count += 1
                    self.downloaded_urls.add(url)
                else:
                    print(f"  ✗ Failed to save")
            else:
                print(f"  ✗ Failed to extract content")
            
            # Be polite - delay between requests
            if i < total:
                time.sleep(self.delay)
        
        print(f"\n✅ Successfully downloaded {success_count}/{total} articles")
        return success_count
    
    def save_metadata(self):
        """Save metadata JSON file"""
        metadata_file = self.output_dir / 'metadata.json'
        with open(metadata_file, 'w', encoding='utf-8') as f:
            json.dump(self.metadata, f, indent=2, ensure_ascii=False)
        print(f"\n📊 Metadata saved to {metadata_file}")
    
    def scrape_category(self, category_url, max_articles_per_category=20):
        """Scrape a full category"""
        links = self.extract_article_links(category_url)
        if links:
            self.scrape_articles(links, max_articles=max_articles_per_category)


def main():
    parser = argparse.ArgumentParser(description='Scrape Investopedia articles')
    parser.add_argument('--max-articles', type=int, default=20,
                       help='Maximum articles per category (default: 20)')
    parser.add_argument('--delay', type=float, default=2,
                       help='Delay between requests in seconds (default: 2)')
    parser.add_argument('--output-dir', type=str, default='data/raw',
                       help='Output directory (default: data/raw)')
    parser.add_argument('--categories', type=str, nargs='+',
                       choices=['personal-finance', 'economy', 'investing', 'all'],
                       default=['all'],
                       help='Categories to scrape (default: all)')
    
    args = parser.parse_args()
    
    # Define category URLs
    categories = {
        'personal-finance': 'https://www.investopedia.com/personal-finance-4427760',
        'economy': 'https://www.investopedia.com/economy-4689801',
        'investing': 'https://www.investopedia.com/investing-4427685'
    }
    
    # Determine which categories to scrape
    if 'all' in args.categories:
        selected_categories = categories
    else:
        selected_categories = {k: v for k, v in categories.items() if k in args.categories}
    
    print("="*80)
    print("INVESTOPEDIA ARTICLE SCRAPER")
    print("="*80)
    print(f"\n📋 Configuration:")
    print(f"  • Categories: {', '.join(selected_categories.keys())}")
    print(f"  • Max articles per category: {args.max_articles}")
    print(f"  • Delay between requests: {args.delay}s")
    print(f"  • Output directory: {args.output_dir}")
    print(f"\n⏳ Starting in 3 seconds...\n")
    time.sleep(3)
    
    scraper = InvestopediaScraper(output_dir=args.output_dir, delay=args.delay)
    
    total_downloaded = 0
    
    for category_name, category_url in selected_categories.items():
        print(f"\n{'='*80}")
        print(f"CATEGORY: {category_name.upper()}")
        print(f"{'='*80}")
        
        scraper.scrape_category(category_url, max_articles_per_category=args.max_articles)
        total_downloaded += len([m for m in scraper.metadata if category_name in m.get('url', '')])
    
    # Save metadata
    scraper.save_metadata()
    
    print(f"\n{'='*80}")
    print(f"SUMMARY")
    print(f"{'='*80}")
    print(f"  📥 Total articles downloaded: {len(scraper.metadata)}")
    print(f"  📁 Saved to: {args.output_dir}")
    print(f"  ✅ Done!")
    print(f"{'='*80}\n")


if __name__ == "__main__":
    main()
