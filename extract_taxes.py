import os
import pandas as pd
import json
import re

def clean_number(text):
    """حذف تمام کاراکترهای اضافی و تبدیل اعداد داخل پرانتز به عدد منفی"""
    if pd.isna(text) or not text or str(text).strip() in ['--', '', 'nan']: 
        return 0
    text = str(text).strip()
    is_negative = '(' in text or ')' in text or '-' in text
    # پاکسازی کاراکترهای غیر عددی
    text = re.sub(r'[^\d۰-۹]', '', text) 
    if not text: 
        return 0
    val = int(text)
    return -val if is_negative else val

def normalize_text(text):
    """یکسان‌سازی ی و ک عربی و فارسی برای جلوگیری از خطای جستجو"""
    if not isinstance(text, str): return ""
    return text.replace('ي', 'ی').replace('ك', 'ک').replace(' ', '').strip()

def extract_taxes():
    csv_path = 'Companies.csv'
    html_dir = 'Codal_HTMLs'
    output_path = 'Companies_Ranked.csv'
    
    df = pd.read_csv(csv_path)
    
    # پیدا کردن نام دقیق ستون‌های مالیات در فایل شما
    col_current = df.columns[2]
    col_prev = df.columns[3]
    
    print(f"در حال جستجوی هوشمندِ مالیات برای {len(df)} شرکت...")
    
    for index, row in df.iterrows():
        symbol = str(row['نماد']).strip()
        html_path = os.path.join(html_dir, f"{symbol}.html")
        
        if not os.path.exists(html_path):
            df.at[index, col_current] = 0
            df.at[index, col_prev] = 0
            continue
            
        with open(html_path, 'r', encoding='utf-8') as f:
            html = f.read()
            
        match = re.search(r'var datasource = (\{.*?\});\s*</script>', html, re.DOTALL)
        if not match:
            df.at[index, col_current] = 0
            df.at[index, col_prev] = 0
            continue
            
        data = json.loads(match.group(1))
        
        current_tax = 0
        prev_tax = 0
        
        for sheet in data.get('sheets', []):
            for table in sheet.get('tables', []):
                cells = table.get('cells', [])
                
                tax_section = False
                target_row = None
                
                # مرحله اول: جستجوی منعطف برای یافتن کد ردیف مالیات
                for c in cells:
                    if c.get('columnSequence') == 1:
                        val = normalize_text(c.get('value', ''))
                        
                        # اگر کلمه مالیات و جاری در یک خط با هم بودند
                        if 'مالیات' in val and 'جاری' in val:
                            target_row = c.get('rowCode')
                            break
                        
                        # اگر کلمه مالیات تیتر بود و زیرمجموعه داشت
                        if 'مالیات' in val:
                            tax_section = True
                            
                        # پیدا کردن زیرمجموعه سال جاری
                        if tax_section and 'جاری' in val:
                            target_row = c.get('rowCode')
                            break
                            
                # مرحله دوم: حالا که ردیف را پیدا کردیم، اعداد را استخراج می‌کنیم
                if target_row is not None:
                    for c in cells:
                        if c.get('rowCode') == target_row:
                            if c.get('columnSequence') == 2:   # ستون سال جاری
                                current_tax = clean_number(c.get('value'))
                            elif c.get('columnSequence') == 4: # ستون سال قبل
                                prev_tax = clean_number(c.get('value'))
                    break # توقف جستجو در این جدول
            if target_row is not None:
                break # توقف جستجو در شیت‌ها
                
        df.at[index, col_current] = current_tax
        df.at[index, col_prev] = prev_tax

    print("استخراج تمام شد. در حال مرتب‌سازی...")
    # مرتب‌سازی نزولی (از بیشترین مالیات به کمترین)
    df = df.sort_values(by=col_current, ascending=False)
    
    df.to_csv(output_path, index=False, encoding='utf-8-sig')
    print(f"✅ فایل نهایی و اصلاح‌شده آماده است: {output_path}")

if __name__ == "__main__":
    extract_taxes()
