#!/usr/bin/env python3
"""
Example usage scenarios for the Investopedia scraper
Run different presets based on your needs
"""

import subprocess
import sys

def run_command(description, command):
    """Run a scraper command with description"""
    print(f"\n{'='*80}")
    print(f"SCENARIO: {description}")
    print(f"{'='*80}")
    print(f"Command: {command}\n")
    
    response = input("Run this? (y/n): ")
    if response.lower() == 'y':
        subprocess.run(command, shell=True)
    else:
        print("Skipped.\n")

def main():
    print("INVESTOPEDIA SCRAPER - EXAMPLE SCENARIOS")
    print("="*80)
    
    scenarios = [
        (
            "Quick Test - 5 articles to verify everything works",
            "python investopedia_scraper.py --max-articles 5"
        ),
        (
            "Small Dataset - 30 articles (10 per category) for initial testing",
            "python investopedia_scraper.py --max-articles 10"
        ),
        (
            "Medium Dataset - 60 articles (20 per category) for development",
            "python investopedia_scraper.py --max-articles 20"
        ),
        (
            "Large Dataset - 150 articles (50 per category) for production",
            "python investopedia_scraper.py --max-articles 50 --delay 2"
        ),
        (
            "Personal Finance Only - 30 articles focused on personal finance",
            "python investopedia_scraper.py --categories personal-finance --max-articles 30"
        ),
        (
            "Economy + Investing - 60 articles on markets and economy",
            "python investopedia_scraper.py --categories economy investing --max-articles 30"
        ),
        (
            "Overnight Run - 300 articles with polite 3s delay",
            "python investopedia_scraper.py --max-articles 100 --delay 3"
        ),
    ]
    
    for desc, cmd in scenarios:
        run_command(desc, cmd)
    
    print("\n✅ Done! Check data/raw/ for your downloaded articles.\n")

if __name__ == "__main__":
    main()
