import time
from selenium import webdriver
from selenium.webdriver.chrome.service import Service as ChromeService
from selenium.webdriver.chrome.options import Options
from webdriver_manager.chrome import ChromeDriverManager

class ScrapeService:
    def scrape_url(self, url: str) -> str:
        """
        Uses Selenium to navigate to URL, scroll down to trigger soft loads,
        and returns the full HTML content synchronously.
        """
        chrome_options = Options()
        chrome_options.add_argument("--headless")
        chrome_options.add_argument("--no-sandbox")
        chrome_options.add_argument("--disable-dev-shm-usage")
        chrome_options.add_argument("--window-size=1920,1080")
        
        # webdriver_manager handles downloading the correct chromedriver executable automatically
        service = ChromeService(ChromeDriverManager().install())
        driver = webdriver.Chrome(service=service, options=chrome_options)
        
        try:
            driver.get(url)
            time.sleep(2) # Initial wait
            
            # Scroll multiple times to trigger lazy-loads
            for _ in range(5):
                driver.execute_script("window.scrollBy(0, document.body.scrollHeight);")
                time.sleep(1) # wait for network requests and DOM updates
                
            time.sleep(2) # additional settling time
            
            try:
                # Target Yuque's typical content wrapper specifically, or failback to standard body
                element = driver.execute_script('return document.querySelector(".ne-viewer-body") || document.body;')
                html_content = element.get_attribute("outerHTML")
                if not html_content:
                    html_content = driver.page_source
            except Exception:
                html_content = driver.page_source
                
            return html_content
        finally:
            driver.quit()
