import pandas as pd

def format_taxes_to_toman():
    input_file = 'Companies_Ranked.csv'
    output_file = 'Companies_Billion_Toman.csv'
    
    # خواندن فایل
    df = pd.read_csv(input_file)
    
    # پیدا کردن نام ستون‌ها
    col_current = df.columns[2] # مالیات ۱۴۰۴
    col_prev = df.columns[3]    # مالیات ۱۴۰۳
    
    # ۱. تبدیل هزینه (منفی) به مقدار پرداختی (مثبت)
    # ۲. تقسیم بر 10,000 برای تبدیل میلیون ریال به میلیارد تومان
    # ۳. گرد کردن تا یک رقم اعشار برای خوانایی بهتر
    df[col_current] = (df[col_current] * -1 / 10000).round(1)
    df[col_prev] = (df[col_prev] * -1 / 10000).round(1)
    
    # تغییر نام ستون‌ها برای اینکه واحد مشخص باشد
    df.rename(columns={
        col_current: 'مالیات ۱۴۰۴ (میلیارد تومان)',
        col_prev: 'مالیات ۱۴۰۳ (میلیارد تومان)'
    }, inplace=True)
    
    # مرتب‌سازی نزولی (بیشترین مالیات‌دهنده در ردیف اول)
    df = df.sort_values(by='مالیات ۱۴۰۴ (میلیارد تومان)', ascending=False)
    
    # ذخیره فایل جدید
    df.to_csv(output_file, index=False, encoding='utf-8-sig')
    print(f"✅ فایل جدید با موفقیت ساخته شد: {output_file}")
    
    # نمایش ۵ شرکت برتر در ترمینال
    print("\n۵ شرکت برتر مالیات‌دهنده:")
    print(df[['نماد', 'مالیات ۱۴۰۴ (میلیارد تومان)']].head(5))

if __name__ == "__main__":
    format_taxes_to_toman()
