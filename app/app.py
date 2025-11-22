from fastapi import FastAPI
# Define middle ware
from .core.middle_ware import TimerMiddleware
from .startup import init_redis, init_postgres
# Router
from .routers import authentication_router, production_router
from .utils import cleanup_all_users

# Components
import time, asyncio
from loggers import SystemLogger

# Tags
tags_metadata = [
    {
        "name": "Authentication",
        "description": "Managing about account authentication, access token and token id",
    },
    {
        "name": "Production",
        "description": "All production features existed in API",
    }
]
# Define app
app = FastAPI(openapi_tags = tags_metadata)
app.include_router(router = authentication_router,
                   prefix = "/auth",
                   tags = [tags_metadata[0].get("name")])
app.include_router(router = production_router,
                   tags = [tags_metadata[1].get("name")])

# Add middleware
app.add_middleware(TimerMiddleware)

async def cron_job():
    while True:
        try:
            await cleanup_all_users()
        except Exception as e:
            print(f"Error during cleanup: {e}")
        await asyncio.sleep(60)  # every 5 minutes

@app.on_event("startup")
async def startup_event():
    # Start
    start = time.perf_counter()
    # Init redis
    redis = init_redis()
    # Check connection
    await redis._check_redis_connection()
    # Postgres
    postgres_client = init_postgres()
    # Check connect
    await postgres_client._connect_postgres()
    # Create schema
    await postgres_client.create_schema()

    # Create background worker cron job for deleting expiration key
    asyncio.create_task(cron_job())

    # Measure time for processing
    SystemLogger.success(f"Start up done after: {round(time.perf_counter() - start,1)}s")