# IMPORTANT: LEGACY V0 CODE - Deprecated since version 1.0.0, scheduled for removal April 1, 2026
# This file is part of the legacy (V0) implementation of OpenHands and will be removed soon as we complete the migration to V1.
# OpenHands V1 uses the Software Agent SDK for the agentic core and runs a new application server. Please refer to:
#   - V1 agentic core (SDK): https://github.com/OpenHands/software-agent-sdk
#   - V1 application server (in this repo): openhands/app_server/
# Unless you are working on deprecation, please avoid extending this legacy file and consult the V1 codepaths above.
# Tag: Legacy-V0
# This module belongs to the old V0 web server. The V1 application server lives under openhands/app_server/.
import os
from contextlib import asynccontextmanager

import socketio
from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles

from openhands.server.app import app as base_app
from openhands.server.html import (
    STATIC_ASSET_BASE_PATH,
    get_runtime_base_path,
    render_runtime_index_html,
)
from openhands.server.listen_socket import sio
from openhands.server.middleware import (
    CacheControlMiddleware,
    InMemoryRateLimiter,
    LocalhostCORSMiddleware,
    RateLimitMiddleware,
    RuntimeBasePathMiddleware,
)

if os.getenv('SERVE_FRONTEND', 'true').lower() == 'true':

    @base_app.get('/', include_in_schema=False)
    @base_app.get('/{path:path}', include_in_schema=False)
    async def serve_runtime_shell(request: Request, path: str = ''):
        runtime_base_path = get_runtime_base_path(request)
        return HTMLResponse(render_runtime_index_html(runtime_base_path))


base_app.add_middleware(LocalhostCORSMiddleware)
base_app.add_middleware(CacheControlMiddleware)
base_app.add_middleware(
    RateLimitMiddleware,
    rate_limiter=InMemoryRateLimiter(requests=10, seconds=1),
)

socket_app = socketio.ASGIApp(sio, other_asgi_app=base_app)


@asynccontextmanager
async def root_lifespan(app: FastAPI):
    # Mounted sub-applications do not reliably run their own lifespan handlers,
    # so explicitly delegate startup/shutdown to the base app.
    async with base_app.router.lifespan_context(base_app):
        yield


root_app = FastAPI(lifespan=root_lifespan)
if os.getenv('SERVE_FRONTEND', 'true').lower() == 'true':
    root_app.mount(
        STATIC_ASSET_BASE_PATH,
        StaticFiles(directory='./frontend/build', html=False),
        name='frontend-static',
    )
root_app.add_middleware(RuntimeBasePathMiddleware)
root_app.mount('/', socket_app)
app = root_app
