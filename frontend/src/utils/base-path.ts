declare global {
  interface Window {
    __OPENHANDS_RUNTIME__?: {
      apiBasePath?: string;
      basePath?: string;
      socketPath?: string;
      staticAssetBasePath?: string;
    };
    __reactRouterContext?: {
      basename?: string;
    };
  }
}

const normalizeBasePath = (basePath?: string | null): string => {
  const normalized = basePath?.trim();

  if (!normalized || normalized === "/") {
    return "";
  }

  const withLeadingSlash = normalized.startsWith("/")
    ? normalized
    : `/${normalized}`;

  return withLeadingSlash.replace(/\/+$/, "");
};

const getRuntimeBasePath = (): string =>
  normalizeBasePath(
    window.__OPENHANDS_RUNTIME__?.basePath ||
      window.__reactRouterContext?.basename,
  );

const getRuntimeApiBasePath = (): string =>
  normalizeBasePath(window.__OPENHANDS_RUNTIME__?.apiBasePath) ||
  getRuntimeBasePath();

export const withBasePath = (path: string): string => {
  const appBasePath = getRuntimeBasePath();
  if (!path) {
    return appBasePath || "/";
  }

  if (/^[a-zA-Z][a-zA-Z\d+.-]*:/.test(path) || path.startsWith("//")) {
    return path;
  }

  const normalizedPath = path.startsWith("/") ? path : `/${path}`;

  if (!appBasePath) {
    return normalizedPath;
  }

  if (normalizedPath === "/") {
    return `${appBasePath}/`;
  }

  return `${appBasePath}${normalizedPath}`;
};

export const stripBasePath = (path: string): string => {
  const appBasePath = getRuntimeBasePath();

  if (!appBasePath || !path.startsWith(appBasePath)) {
    return path || "/";
  }

  return path.slice(appBasePath.length) || "/";
};

export const getAppUrl = (path: string): string =>
  new URL(withBasePath(path), window.location.origin).toString();

export const getApiBaseUrl = (): string => {
  const apiBasePath = getRuntimeApiBasePath();
  const backendHost =
    (import.meta.env.VITE_BACKEND_BASE_URL as string | undefined) ||
    window.location.host;

  return `${window.location.protocol}//${backendHost}${apiBasePath}`;
};

export const getSocketIoPath = (): string =>
  window.__OPENHANDS_RUNTIME__?.socketPath || withBasePath("/socket.io");
