import requests
import json

api_url = "http://localhost:8000/api/scrape"
payload = {"url": "https://hzins.yuque.com/xfyatf/cf_records/hl6q6zt60cl1dq4u"}
headers = {"Content-Type": "application/json"}

print(f"请求抓取: {payload['url']}")
print("正在等待 Playwright 打开网页并滚动，需要大概 10~15 秒，请稍候...")

try:
    response = requests.post(api_url, json=payload, headers=headers)
    if response.status_code == 200:
        data = response.json()
        html_content = data.get("content", "")
        print(f"\n🎉 成功! 获取到了完整的 HTML 内容, 长度: {len(html_content)} 字符.")
        
        # 保存到本地文件方便查看
        with open("output.html", "w", encoding="utf-8") as f:
            f.write(html_content)
        print("✅ 内容已保存到当前目录的 output.html。你可以用浏览器打开它看看结构。")
    else:
        print(f"❌ 失败: 状态码 {response.status_code}\n详情: {response.text}")
except requests.exceptions.ConnectionError:
    print("❌ 无法连接到服务，请确认 FastAPI 服务已经启动 (uvicorn app:app --host 0.0.0.0 --port 8000)")
except Exception as e:
    print(f"❌ 发生错误: {e}")
