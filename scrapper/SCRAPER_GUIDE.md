# Investopedia Scraper - Quick Start Guide

## Installation

1. **Install required libraries:**
```bash
pip install requests beautifulsoup4 lxml
```

2. **Verify installation:**
```bash
python investopedia_scraper.py --help
```

## Basic Usage

### Download 20 articles from ALL categories (Personal Finance, Economy, Investing)
```bash
python investopedia_scraper.py
```

### Download 50 articles from all categories
```bash
python investopedia_scraper.py --max-articles 50
```

### Download from specific categories only
```bash
# Only Personal Finance
python investopedia_scraper.py --categories personal-finance --max-articles 30

# Only Economy
python investopedia_scraper.py --categories economy --max-articles 25

# Personal Finance + Investing
python investopedia_scraper.py --categories personal-finance investing --max-articles 40
```

### Adjust download speed (be more polite to servers)
```bash
# 3 second delay between requests (slower, more polite)
python investopedia_scraper.py --delay 3 --max-articles 100

# 1 second delay (faster, but use carefully)
python investopedia_scraper.py --delay 1 --max-articles 30
```

### Custom output directory
```bash
python investopedia_scraper.py --output-dir my_finance_docs --max-articles 50
```

## Recommended Workflow for Your RAG Pipeline

### Step 1: Quick Test (5 articles)
```bash
python investopedia_scraper.py --max-articles 5
```
Check `data/raw/` to verify articles are downloading correctly.

### Step 2: Small Dataset (30 articles - 10 per category)
```bash
python investopedia_scraper.py --max-articles 10
```

### Step 3: Medium Dataset (60 articles - 20 per category)
```bash
python investopedia_scraper.py --max-articles 20
```

### Step 4: Large Dataset (150 articles - 50 per category)
```bash
python investopedia_scraper.py --max-articles 50 --delay 2
```

### Step 5: Maximum Dataset (300+ articles)
```bash
# Run overnight with polite delay
python investopedia_scraper.py --max-articles 100 --delay 3
```

## Output Structure

```
data/raw/
├── metadata.json                           # Metadata for all articles
├── what_is_compound_interest.txt          # Article 1
├── how_to_invest_in_stocks.txt            # Article 2
├── understanding_inflation.txt             # Article 3
└── ...
```

Each text file contains:
```
Title: What Is Compound Interest?
Source: https://www.investopedia.com/terms/c/compoundinterest.asp
Published: 2024-01-15

================================================================================

[Clean article content here...]
```

## Monitoring Progress

The scraper shows real-time progress:
```
================================================================================
CATEGORY: PERSONAL-FINANCE
================================================================================

📂 Scraping category: https://www.investopedia.com/personal-finance-4427760
  ✓ Found 45 article links

📥 Downloading 20 articles...

[1/20] https://www.investopedia.com/terms/b/budget.asp
  ✓ Saved: What Is a Budget? Plus 11 Budgeting Myths Holding You Back...

[2/20] https://www.investopedia.com/terms/s/savings.asp
  ✓ Saved: Savings Definition: Types, How to Save, and How to Invest...

...
```

## Tips for Best Results

### 1. **Start Small**
Don't scrape hundreds of articles on first run. Start with 5-10 to ensure everything works.

### 2. **Be Respectful**
- Default delay is 2 seconds between requests
- Don't go below 1 second delay
- Avoid running multiple instances simultaneously

### 3. **Check Quality**
After downloading, open a few random files to verify:
```bash
# View a random article
cat data/raw/*.txt | head -50
```

### 4. **Monitor Metadata**
Check `metadata.json` for statistics:
```bash
# Pretty print metadata
python -m json.tool data/raw/metadata.json | less
```

### 5. **Resume Interrupted Downloads**
The scraper tracks downloaded URLs. If interrupted, just run again:
```bash
python investopedia_scraper.py --max-articles 50
```
It will skip already downloaded articles.

## Troubleshooting

### Problem: "No articles downloaded"
**Solution:** Check your internet connection or try increasing delay:
```bash
python investopedia_scraper.py --delay 3
```

### Problem: "Content too short" warnings
**Solution:** This is normal - some pages are navigation/category pages, not articles. The scraper filters these out.

### Problem: Rate limiting / 429 errors
**Solution:** You're requesting too fast. Increase delay:
```bash
python investopedia_scraper.py --delay 5 --max-articles 20
```

### Problem: Empty or malformed articles
**Solution:** Investopedia occasionally changes their HTML structure. The scraper has multiple fallback methods, but some articles may still fail.

## Advanced: Scraping Specific Topics

### Want articles on specific topics?

1. Go to Investopedia and search for your topic
2. Copy the category/topic page URL
3. Modify the script (lines 333-337) to add your custom URL:

```python
categories = {
    'personal-finance': 'https://www.investopedia.com/personal-finance-4427760',
    'economy': 'https://www.investopedia.com/economy-4689801',
    'investing': 'https://www.investopedia.com/investing-4427685',
    'retirement': 'https://www.investopedia.com/retirement-planning-4689695',  # Add this
    'crypto': 'https://www.investopedia.com/cryptocurrency-4427699'  # Or this
}
```

## Typical Download Times

| Articles | Delay | Estimated Time |
|----------|-------|----------------|
| 10       | 2s    | ~30 seconds    |
| 30       | 2s    | ~2 minutes     |
| 60       | 2s    | ~4 minutes     |
| 100      | 2s    | ~7 minutes     |
| 100      | 3s    | ~10 minutes    |

## Next Steps: Using with RAG Pipeline

Once you have downloaded articles:

1. **Verify document count:**
```bash
ls -1 data/raw/*.txt | wc -l
```

2. **Check total words:**
```bash
wc -w data/raw/*.txt | tail -1
```

3. **Ready for your RAG pipeline!**
Your Phase 2 document ingestion pipeline can now read from `data/raw/`

## Example: Getting Started Right Now

```bash
# 1. Install dependencies
pip install requests beautifulsoup4 lxml

# 2. Download 30 high-quality finance articles (perfect starter set)
python investopedia_scraper.py --max-articles 10 --delay 2

# 3. Check what you got
ls -lh data/raw/
cat data/raw/metadata.json

# 4. You're ready for RAG pipeline development!
```

## Questions?

- Check `metadata.json` for article statistics
- Inspect any `.txt` file to see content quality
- Adjust `--max-articles` and `--delay` based on your needs
