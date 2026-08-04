import os
import time
import random
import pandas as pd
import requests
from playwright.sync_api import sync_playwright
from playwright_stealth import Stealth

def download_codal_stealth():
    csv_path = os.path.expanduser('~/Downloads/Codal/Companies.csv')
    
    if not os.path.exists(csv_path):
        print(f"خطا: فایل {csv_path} پیدا نشد.")
        return

    df = pd.read_csv(csv_path)
    print(f"تعداد کل شرکت‌ها در فایل: {len(df)}")
    
    output_dir = os.path.expanduser('~/Downloads/Codal/Codal_HTMLs')
    os.makedirs(output_dir, exist_ok=True)

    api_headers = {
        'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/125.0.0.0 Safari/537.36',
        'Referer': 'https://www.codal.ir/',
        'Accept': 'application/json, text/javascript, */*; q=0.01'
    }

    with Stealth().use_sync(sync_playwright()) as p:
        browser = p.chromium.launch(channel="chrome", headless=True)
        context = browser.new_context(
            viewport={'width': 1920, 'height': 1080},
            user_agent='Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/125.0.0.0 Safari/537.36'
        )
        page = context.new_page()
        
        for index, row in df.iterrows():
            symbol = str(row.get('نماد', '')).strip()
            if not symbol or symbol == 'nan':
                continue
            
            # --- THE RESUME LOGIC ---
            # If the HTML file already exists on your Mac, skip the download completely
            file_path = os.path.join(output_dir, f"{symbol}.html")
            if os.path.exists(file_path):
                print(f"[{index+1}/{len(df)}] پرش از {symbol} (فایل از قبل موجود است)...")
                continue
            # ------------------------

            print(f"\n[{index+1}/{len(df)}] در حال پردازش: {symbol}...")
            api_url = f"https://search.codal.ir/api/search/v2/q?Symbol={symbol}&LetterType=6&Audited=true&PageNumber=1&search=true"
            
            try:
                res = requests.get(api_url, headers=api_headers, timeout=15)
                
                if res.status_code == 404:
                    print(f"-> خطا: آدرس جستجوی کدال پیدا نشد.")
                    continue
                elif res.status_code != 200:
                    print(f"-> مسدود شدن درخواست API (کد {res.status_code}). توقف ۵ دقیقه‌ای...")
                    time.sleep(300) 
                    continue

                data = res.json()
                letters = data.get('Letters', [])
                
                if not letters:
                    print(f"-> گزارشی برای {symbol} یافت نشد.")
                    continue
                    
                url = letters[0].get('Url')
                if not url:
                    continue
                    
                base_url = f"https://www.codal.ir{url}" if url.startswith('/') else url
                    
                print_url = base_url.replace('Decision.aspx', 'Print.aspx')
                if 'sheetId=' not in print_url:
                    print_url += '&sheetId=1' 
                
                print(f"-> در حال دانلود: {print_url}")
                page.goto(print_url, timeout=90000)
                page.wait_for_load_state('networkidle')
                html_content = page.content()
                
                if "خطای ناشناخته‌ای رخ داده است" in html_content or "خطای سیستمی" in html_content:
                    print("-> ⚠️ سرور کدال در نسخه چاپی کرش کرد! تلاش مجدد با صفحه اصلی (Decision)...")
                    decision_url = base_url
                    if 'sheetId=' not in decision_url:
                        decision_url += '&sheetId=1'
                        
                    page.goto(decision_url, timeout=90000)
                    page.wait_for_load_state('networkidle')
                    page.wait_for_timeout(3000)
                    html_content = page.content()

                with open(file_path, 'w', encoding='utf-8') as f:
                    f.write(html_content)
                print(f"-> موفقیت! فایل ذخیره شد: {symbol}.html")
                
                delay = random.uniform(8.5, 14.2)
                print(f"-> {delay:.1f} ثانیه توقف برای جلوگیری از مسدود شدن...")
                time.sleep(delay)
                
            except Exception as e:
                print(f"-> خطا در پردازش {symbol}: {e}")
                
        browser.close()

if __name__ == "__main__":
    download_codal_stealth()
