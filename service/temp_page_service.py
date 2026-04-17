import os
import json
import time
import uuid
import shutil

class TempPageService:
    def __init__(self, base_dir="temp_pages"):
        self.base_dir = base_dir
        os.makedirs(self.base_dir, exist_ok=True)
        
    def save_page(self, html_content: str) -> str:
        """Save HTML and return a unique page ID. TTL is 24 hours."""
        page_id = str(uuid.uuid4())
        page_dir = os.path.join(self.base_dir, page_id)
        os.makedirs(page_dir, exist_ok=True)
        
        # Save HTML
        with open(os.path.join(page_dir, "content.html"), "w", encoding="utf-8") as f:
            f.write(html_content)
            
        # Save Metadata (expires in 24 hours = 86400 seconds)
        expires_at = time.time() + 86400
        meta = {"expires_at": expires_at}
        with open(os.path.join(page_dir, "meta.json"), "w", encoding="utf-8") as f:
            json.dump(meta, f)
            
        return page_id

    def get_page(self, page_id: str) -> str:
        """Retrieve HTML if not expired. Returns None if expired or not found."""
        page_dir = os.path.join(self.base_dir, page_id)
        meta_path = os.path.join(page_dir, "meta.json")
        html_path = os.path.join(page_dir, "content.html")
        
        if not os.path.exists(meta_path) or not os.path.exists(html_path):
            return None
            
        with open(meta_path, "r", encoding="utf-8") as f:
            meta = json.load(f)
            
        if time.time() > meta.get("expires_at", 0):
            # Clean it up right away if TTL has expired upon access attempt
            shutil.rmtree(page_dir, ignore_errors=True)
            return None
            
        with open(html_path, "r", encoding="utf-8") as f:
            return f.read()
            
    def cleanup_expired(self):
        """Iterate over all temp pages and delete expired ones. Called by Background Task."""
        if not os.path.exists(self.base_dir):
            return
            
        for page_id in os.listdir(self.base_dir):
            page_dir = os.path.join(self.base_dir, page_id)
            if not os.path.isdir(page_dir):
                continue
                
            meta_path = os.path.join(page_dir, "meta.json")
            if not os.path.exists(meta_path):
                shutil.rmtree(page_dir, ignore_errors=True)
                continue
                
            try:
                with open(meta_path, "r", encoding="utf-8") as f:
                    meta = json.load(f)
                if time.time() > meta.get("expires_at", 0):
                    shutil.rmtree(page_dir, ignore_errors=True)
            except Exception:
                shutil.rmtree(page_dir, ignore_errors=True)
