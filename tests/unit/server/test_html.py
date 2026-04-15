from unittest.mock import patch

from fastapi import Request

from openhands.server.html import (
    STATIC_ASSET_BASE_PATH,
    get_runtime_base_path,
    render_runtime_index_html,
)


def _make_request(headers: dict[str, str] | None = None) -> Request:
    scope = {
        'type': 'http',
        'method': 'GET',
        'path': '/',
        'headers': [
            (key.lower().encode('latin-1'), value.encode('latin-1'))
            for key, value in (headers or {}).items()
        ],
    }
    return Request(scope)


def test_get_runtime_base_path_prefers_request_headers():
    request = _make_request({'X-OpenHands-Base-Path': '/tenant/demo/openhands'})

    assert get_runtime_base_path(request) == '/tenant/demo/openhands'


def test_get_runtime_base_path_defaults_to_root_without_header():
    request = _make_request()

    assert get_runtime_base_path(request) == '/'


def test_render_runtime_index_html_injects_runtime_config():
    template = (
        '<html><head>'
        '<script>window.__reactRouterContext = {"basename":"/","ssr":false};'
        'window.__reactRouterContext.stream = null;</script>'
        '<script type="module">import "/__openhands_static__/assets/entry.js";</script>'
        '</head><body></body></html>'
    )

    with patch('openhands.server.html._load_index_html', return_value=template):
        html = render_runtime_index_html('/tenant/demo/openhands')

    assert 'window.__OPENHANDS_RUNTIME__' in html
    assert '"basePath":"/tenant/demo/openhands"' in html
    assert f'"staticAssetBasePath":"{STATIC_ASSET_BASE_PATH}"' in html
    assert '"basename":"/tenant/demo/openhands"' in html
