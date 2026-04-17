import asyncio
from service.scrape_service import ScrapeService

# 该文件仅用于单独裸测 Selenium 驱动，
# 方便您在终端直接查验 "避开 C++ 抓取" 是否跑得通
def test_direct_sync():
    url = "https://hzins.yuque.com/xfyatf/cf_records/zl5uuloq391a9ukx"
    print(f"🌍 正在本地运行同步 Selenium 测试，网址: {url}")
    print("⏳ 等待无头浏览器执行...")
    
    service = ScrapeService()
    try:
        html_content = service.scrape_url(url)
        print(f"🎉 抓取成功！获取得字符: {len(html_content)}")
        with open("output.html", "w", encoding="utf-8") as f:
            f.write(html_content)
        print("✅ output.html 保存完成！")
    except Exception as e:
        print(f"❌ 发生错误: {e}")

if __name__ == "__main__":
    test_direct_sync()
