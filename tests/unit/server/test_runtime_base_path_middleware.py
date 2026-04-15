import pytest

from openhands.server.middleware import RuntimeBasePathMiddleware


@pytest.mark.asyncio
async def test_runtime_base_path_middleware_strips_prefix():
    captured_scope = None

    async def app(scope, receive, send):
        nonlocal captured_scope
        captured_scope = scope

    middleware = RuntimeBasePathMiddleware(app)
    scope = {
        'type': 'http',
        'path': '/tenant/demo/openhands/api/options/models',
        'raw_path': b'/tenant/demo/openhands/api/options/models',
        'headers': [(b'x-openhands-base-path', b'/tenant/demo/openhands')],
    }

    async def receive():
        return {'type': 'http.request'}

    async def send(message):
        return None

    await middleware(scope, receive, send)

    assert captured_scope is not None
    assert captured_scope['path'] == '/api/options/models'
    assert captured_scope['root_path'] == '/tenant/demo/openhands'


@pytest.mark.asyncio
async def test_runtime_base_path_middleware_noop_without_prefix_header():
    captured_scope = None

    async def app(scope, receive, send):
        nonlocal captured_scope
        captured_scope = scope

    middleware = RuntimeBasePathMiddleware(app)
    scope = {
        'type': 'http',
        'path': '/api/options/models',
        'raw_path': b'/api/options/models',
        'headers': [],
    }

    async def receive():
        return {'type': 'http.request'}

    async def send(message):
        return None

    await middleware(scope, receive, send)

    assert captured_scope is not None
    assert captured_scope['path'] == '/api/options/models'
