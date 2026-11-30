import os
import time
import feedparser
from google import genai
from playwright.sync_api import sync_playwright

# 1. Apni details yahan likhein
GEMINI_API_KEY = "AQ.Ab8RN6KJpo0L2wBLvy5g83B26-uuRH9XaW7eY-p4_Fw9tLFRGQ"
WEBSITE_URL = "https://awaamraaj.pk/" # Apna link likhein
EMAIL = "shahzaibk2171@gmail.com"           # Apna email ya phone likhein
PASSWORD = "shahzaib2171967"              # Apna password likhein

# 2. Pakistan ki 10 taaza khabrein uthana
rss_url = "https://google.com"
feed = feedparser.parse(rss_url)
top_10_news = feed.entries[:10]

client = genai.Client(api_key=GEMINI_API_KEY)

# 3. Browser khol kar login karna aur 10 posts karna
with sync_playwright() as p:
    browser = p.chromium.launch(headless=True)
    page = browser.new_page()
    
    # Website kholna aur Login karna
    page.goto(WEBSITE_URL)
    page.wait_for_timeout(2000)
    
    # "Email or phone" wale box ya pehle text/email box ko bharna
    email_box = page.locator('input[placeholder*="Email" i], input[placeholder*="phone" i], input[type="text"], input[type="email"]').first
    email_box.fill(EMAIL)
    
    # Password box ko bharna
    page.locator('input[type="password"]').first.fill(PASSWORD)
    
    # Login button dabana
    page.locator('button[type="submit"], input[type="submit"], button:has-text("Log"), button:has-text("Sign")').first.click()
    page.wait_for_timeout(4000) # Login hone ke baad 4 second rukna
    
    # 10 posts karna
    for index, news in enumerate(top_10_news, start=1):
        try:
            prompt = f"Is taaza Pakistani khabar par ek mukhtasar, maloomati aur dilchasp Urdu post likhein (sirf Urdu text likhein, koi izafi baat ya heading nahi): {news.title}"
            response = client.models.generate_content(
                model="gemini-2.5-flash",
                contents=prompt,
            )
            urdu_post = response.text.strip()
            
            # Har post ke liye page dobara load karna
            page.goto(WEBSITE_URL)
            page.wait_for_timeout(2000)
            
            # Post box (textarea) mein likhna aur submit karna
            page.locator('textarea').first.fill(urdu_post)
            page.locator('button[type="submit"], input[type="submit"], button:has-text("Post"), button:has-text("Submit"), button:has-text("Publish")').first.click()
            
            print(f"Post {index}/10 ho gayi!")
            time.sleep(5)
            
        except Exception as e:
            print(f"Post {index} mein masla aaya: {e}")
            
    browser.close()
    print("Tamam 10 posts mukammal ho gayin!")
