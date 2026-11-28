from fastapi import FastAPI, Request, Response, HTTPException
from fastapi.responses import PlainTextResponse
import time
import random
from datetime import datetime

app = FastAPI(title="My FastAPI App")

START_TIME = time.time()

@app.get("/health")
@app.get("/healthz")
async def health():
    return {"status": "ok", "uptime_seconds": round(time.time() - START_TIME, 2)}

@app.get("/ready")
@app.get("/readyz")
async def ready():
    return {"status": "ready"}

@app.get("/metrics", response_class=PlainTextResponse)
async def metrics():
    uptime = time.time() - START_TIME
    return f"""# HELP app_uptime_seconds Uptime of the application
# TYPE app_uptime_seconds gauge
app_uptime_seconds {uptime:.2f}

# HELP http_requests_total Total HTTP requests (demo)
# TYPE http_requests_total counter
http_requests_total{{method="GET",endpoint="/health"}} 42
"""

@app.get("/")
async def root():
    return {
        "message": "SRE Practice API",
        "docs": "/docs",
        "endpoints": [
            "/health", "/ready", "/metrics",
            "/echo", "/headers",
            "/status/{code}", "/slow", "/error", "/random"
        ]
    }

@app.get("/echo")
async def echo(request: Request):
    """Возвращает всё, что пришло в запросе"""
    return {
        "method": request.method,
        "url": str(request.url),
        "headers": dict(request.headers),
        "client": request.client.host if request.client else None,
        "query_params": dict(request.query_params),
    }

@app.get("/headers")
async def headers(request: Request):
    """Особенно полезно смотреть X-Forwarded-* заголовки от Nginx"""
    return dict(request.headers)

@app.get("/status/{code}")
async def status_code(code: int):
    """Вернуть любой статус-код (для тестирования мониторинга/алертов)"""
    return Response(
        content=f'{{"status_code": {code}}}',
        status_code=code,
        media_type="application/json"
    )

@app.get("/slow")
async def slow(delay: float = 2.0):
    """Искусственная задержка (тестируем таймауты, latency)"""
    await asyncio_sleep(delay)
    return {
        "message": f"Slept for {delay} seconds",
        "timestamp": datetime.utcnow().isoformat()
    }

@app.get("/error")
async def error():
    """Гарантированная 500-ка"""
    raise HTTPException(status_code=500, detail="Intentional server error for SRE practice")

@app.get("/random")
async def random_status():
    """Случайный статус (для тестирования error rate)"""
    code = random.choice([200, 200, 200, 400, 500, 503])
    return Response(
        content=f'{{"status": {code}}}',
        status_code=code,
        media_type="application/json"
    )

# helper
import asyncio
async def asyncio_sleep(seconds: float):
    await asyncio.sleep(seconds)