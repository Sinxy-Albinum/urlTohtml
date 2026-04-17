from fastapi import FastAPI
import asyncio
from typing import AsyncGenerator
from contextlib import asynccontextmanager
from controller.scrape_controller import router as scrape_router
from service.temp_page_service import TempPageService

async def periodic_cleanup():
    """Background loop that cleans up TTL expired webpages periodically."""
    service = TempPageService()
    while True:
        try:
            service.cleanup_expired()
        except Exception as e:
            print(f"Cleanup error: {e}")
        # Execute cleanup every 1 hour (3600 seconds)
        await asyncio.sleep(3600)

@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncGenerator:
    # Startup actions
    cleanup_task = asyncio.create_task(periodic_cleanup())
    yield
    # Shutdown actions
    cleanup_task.cancel()

app = FastAPI(title="URL Scraper Service (Selenium Style)", version="2.0.0", lifespan=lifespan)

# Mount Routers (Controllers)
app.include_router(scrape_router, prefix="/api")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("app:app", host="0.0.0.0", port=8000, reload=True)
