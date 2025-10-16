export function setToken(token: string) {
  const days = 7;
  const expires = new Date(Date.now() + days * 24 * 60 * 60 * 1000).toUTCString();
  document.cookie = `token=${encodeURIComponent(token)}; expires=${expires}; path=/`;
}

export function clearToken() {
  document.cookie = "token=; Max-Age=0; path=/";
}

export function getToken(): string | null {
  const m =
    typeof document !== "undefined"
      ? document.cookie
          .split("; ")
          .find((r) => r.startsWith("token="))
          ?.split("=")[1]
      : null;
  return m ? decodeURIComponent(m) : null;
}
