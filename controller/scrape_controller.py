from fastapi import APIRouter, Depends, HTTPException, Request
from fastapi.responses import HTMLResponse
from pydantic import BaseModel, HttpUrl
import concurrent.futures
from service.scrape_service import ScrapeService
from service.temp_page_service import TempPageService

router = APIRouter()

class ScrapeRequest(BaseModel):
    url: HttpUrl

class ScrapeResponse(BaseModel):
    temp_url: str
    message: str

def get_scrape_service() -> ScrapeService:
    return ScrapeService()

def get_temp_page_service() -> TempPageService:
    return TempPageService()

# Setting up ThreadPoolExecutor because Selenium is purely synchronous
# This prevents our single-threaded FastAPI endpoints from blocking others
executor = concurrent.futures.ThreadPoolExecutor(max_workers=3)

@router.post("/scrape", response_model=ScrapeResponse)
async def scrape_endpoint(
    request: ScrapeRequest,
    fastapi_req: Request,
    scrape_service: ScrapeService = Depends(get_scrape_service),
    temp_service: TempPageService = Depends(get_temp_page_service)
):
    """
    Triggers Selenium Scrape in a background thread pool, caches the result physically, 
    and returns a short-lived URL.
    """
    try:
        url_str = str(request.url)
        loop = fastapi_req.scope["app"].loop 
        
        # This will securely wait for selenium to finish scrolling the lazy-load images!
        content = await loop.run_in_executor(executor, scrape_service.scrape_url, url_str)
        
        # Save temp page into file system (valid 24h)
        page_id = temp_service.save_page(content)
        
        # Build URL to return
        base_url = str(fastapi_req.base_url).rstrip("/")
        temp_url = f"{base_url}/api/page/{page_id}"
        
        return ScrapeResponse(temp_url=temp_url, message="抓取成功！文件已缓存，24小时后将自动销毁。")
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/page/{page_id}", response_class=HTMLResponse)
async def view_temp_page(
    page_id: str,
    temp_service: TempPageService = Depends(get_temp_page_service)
):
    """
    Resolves the temporary page id. Generates a 404 if expired or deleted.
    Injects the "Copy for WeCom" functionality directly onto the page.
    """
    html_content = temp_service.get_page(page_id)
    if not html_content:
        raise HTTPException(status_code=404, detail="Page not found or has expired.")
        
    # WeCom Mail requires specifically HTML Clipboard formatting. 
    # By extracting the rendered HTML structure, and putting it as 'text/html' inside the Clipboard API blob, 
    # it carries all inline styles to WeCom. 
    injection = """
    <!-- COPY UI WRAPPER INJECTION -->
    <div id="wechat-copy-wrapper" style="position: fixed; top: 10px; right: 10px; z-index: 2147483647; background: #ffffff; padding: 15px; border: 1px solid #ddd; border-radius: 6px; box-shadow: 0 4px 15px rgba(0,0,0,0.15);">
        <div style="font-family: sans-serif; font-size: 13px; color: #444; margin-bottom: 8px; font-weight: bold;">邮件/文稿快捷操作</div>
        <button id="wecom-copy-btn" style="padding: 10px 18px; background-color: #07C160; color: white; border: none; border-radius: 4px; cursor: pointer; font-weight: bold; font-size: 14px; width: 100%;">复制为企微邮件富文本格式</button>
        <div id="copy-status" style="margin-top: 8px; font-size: 13px; color: #07C160; display: none; text-align: center;">✅ 复制成功，快去邮件粘贴吧！</div>
    </div>
    
    <script>
    document.getElementById('wecom-copy-btn').addEventListener('click', async function() {
        const btn = this;
        const status = document.getElementById('copy-status');
        const wrapper = document.getElementById('wechat-copy-wrapper');
        
        // 隐藏注入的工具面板自身，防止此面板也被复制进客户的HTML里
        wrapper.style.display = 'none';
        
        // 我们抓取的是 body 结构，提取外部完整的真实 HTML 从而完美嵌套企微的框架
        const htmlToCopy = document.documentElement.outerHTML;
        
        try {
            // 用 HTML Blob 加入剪贴板，保留源网页全部CSS和布局，企微原生兼容该机制
            const type = 'text/html';
            const blob = new Blob([htmlToCopy], { type });
            const data = [new ClipboardItem({ [type]: blob })];
            
            await navigator.clipboard.write(data);
            
            // 恢复悬浮窗显示并提示成功
            wrapper.style.display = 'block';
            status.style.display = 'block';
            setTimeout(() => status.style.display = 'none', 4000);
        } catch (err) {
            console.error('复制失败: ', err);
            wrapper.style.display = 'block';
            alert('复制失败，您的浏览器可能不支持访问剪贴板！(如果有安全提示请点击允许) 错误: ' + err);
        }
    });
    </script>
    <!-- END WRAPPER INJECTION -->
    """
    
    # Simple append injection
    if "</body>" in html_content:
        final_html = html_content.replace("</body>", f"{injection}\n</body>")
    else:
        final_html = html_content + injection
        
    return final_html
