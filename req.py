import json
from pathlib import Path
import requests

DUMP_PATH = Path("session_dump.json")
API_EXAMPLE = (
    "https://app.evoluservices.com/merchant/payments/search?searchInput.period=01%2F09%2F2025%2000%3A00%3A00%3B30%2F09%2F2025%2023%3A59%3A59&start=0&limit=1000"  # ajuste para o endpoint real
)


def load_dump(path: Path):
    j = json.loads(path.read_text(encoding="utf-8"))
    return j


def apply_playwright_cookies_to_session(session: requests.Session, cookies):
    """
    cookies: lista no formato do Playwright/context.cookies()
    Aplica cada cookie ao session.cookies com domínio e path corretos.
    """
    for c in cookies:
        name = c.get("name")
        value = c.get("value")
        domain = c.get("domain") or ""
        path_ = c.get("path", "/")
        # requests' create_cookie aceita domain starting with dot
        cookie = requests.cookies.create_cookie(
            name=name, value=value, domain=domain, path=path_
        )
        session.cookies.set_cookie(cookie)


def build_default_headers(dump):
    # Ajuste User-Agent/Referer/Origin conforme necessário
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
        "Accept": "application/json, text/plain, */*",
        "Referer": dump.get("url", ""),
        "Origin": "https://app.evoluservices.com",
    }
    # se existir token no localStorage/sessionStorage, tente aplicar como Bearer
    ls = dump.get("localStorage", {}) or {}
    ss = dump.get("sessionStorage", {}) or {}
    for key in (
        "token",
        "auth_token",
        "access_token",
        "id_token",
        "jwt",
        "authorization",
    ):
        if key in ls:
            headers["Authorization"] = f"Bearer {ls[key]}"
            break
        if key in ss:
            headers["Authorization"] = f"Bearer {ss[key]}"
            break
    return headers


def main():
    dump = load_dump(DUMP_PATH)
    s = requests.Session()

    # 1) aplica cookies
    apply_playwright_cookies_to_session(s, dump.get("cookies", []))
    print(f"[+] Aplicados {len(s.cookies)} cookies na session")

    # 2) headers úteis
    headers = build_default_headers(dump)
    s.headers.update(headers)

    # 3) teste simples: GET na raiz para conferir se estamos "autenticados"
    resp_root = s.get(API_EXAMPLE, timeout=20)
    print("GET /merchant ->", resp_root.text)


if __name__ == "__main__":
    main()