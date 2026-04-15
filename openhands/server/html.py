import json
import re
from functools import lru_cache
from pathlib import Path

from fastapi import Request

from openhands.utils.url import normalize_base_path

STATIC_ASSET_BASE_PATH = '/__openhands_static__'
_BUILD_INDEX_PATH = Path('./frontend/build/index.html')
_BASENAME_PATTERN = re.compile(r'"basename":"[^"]*"')
_REACT_ROUTER_CONTEXT_SCRIPT = '<script>window.__reactRouterContext = '


@lru_cache(maxsize=1)
def _load_index_html() -> str:
    return _BUILD_INDEX_PATH.read_text(encoding='utf-8')


def get_runtime_base_path(request: Request) -> str:
    return normalize_base_path(request.headers.get('x-openhands-base-path'))


def render_runtime_index_html(base_path: str) -> str:
    normalized_base_path = normalize_base_path(base_path)
    runtime_config = {
        'basePath': '' if normalized_base_path == '/' else normalized_base_path,
        'apiBasePath': '' if normalized_base_path == '/' else normalized_base_path,
        'socketPath': (
            f'{normalized_base_path}/socket.io'
            if normalized_base_path != '/'
            else '/socket.io'
        ),
        'staticAssetBasePath': STATIC_ASSET_BASE_PATH,
    }
    runtime_script = (
        '<script>'
        f'window.__OPENHANDS_RUNTIME__ = {json.dumps(runtime_config, separators=(",", ":"))};'
        '</script>'
    )

    html = _BASENAME_PATTERN.sub(
        f'"basename":{json.dumps(runtime_config["basePath"])}',
        _load_index_html(),
        count=1,
    )
    return html.replace(
        _REACT_ROUTER_CONTEXT_SCRIPT,
        f'{runtime_script}{_REACT_ROUTER_CONTEXT_SCRIPT}',
        1,
    )
