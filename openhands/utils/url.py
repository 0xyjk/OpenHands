def normalize_base_path(base_path: str | None) -> str:
    """Normalize a URL base path for serving the app under a prefix."""
    if base_path is None:
        return '/'

    normalized = base_path.strip()
    if not normalized or normalized == '/':
        return '/'

    return '/' + normalized.strip('/')
