import os
import uvicorn
from dotenv import load_dotenv

load_dotenv()

if __name__ == '__main__':
    host = os.getenv("HOST", "0.0.0.0")
    port = int(os.getenv("PORT", "8000"))
    log_level = os.getenv("LOG_LEVEL", "info")
    
    print(f"Starting NeedMint AI Server on {host}:{port}...")
    uvicorn.run(
        "app.main:app",
        host=host,
        port=port,
        log_level=log_level.lower(),
        reload=True
    )
