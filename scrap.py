# login_and_dump_session.py
# pip install playwright requests
# depois: playwright install

import json
import time
from pathlib import Path
from playwright.sync_api import sync_playwright

ERP_LOGIN_URL = "https://signin.evoluservices.com/"
USERNAME = "contato@oftalmocentervet.com.br"
PASSWORD = "Franquia2022"
OUTPUT_FILE = Path("session_dump.json")


def main():
    with sync_playwright() as p:
        browser = p.chromium.launch(
            headless=False
        )  # headless=False reduz chance de bloqueio durante debug
        context = browser.new_context()  # contexto temporário (sem profile persistente)
        page = context.new_page()

        # Vá para a página de login
        page.goto(ERP_LOGIN_URL, wait_until="networkidle")

        # Tente preencher e submeter o formulário automaticamente (ajuste seletores)
        try:
            # Ajuste os seletores conforme seu ERP
            page.fill('input[name="username"]', USERNAME, timeout=3000)
            page.fill('input[name="password"]', PASSWORD, timeout=3000)
            # clique no botão de login (ajuste)
            page.click('button[type="submit"]', timeout=3000)
            page.wait_for_load_state("networkidle", timeout=15000)
        except Exception:
            # Se a automação falhar (ex.: login com SSO/MFA), deixa usuário fazer manualmente
            print(
                "Não foi possível fazer login programaticamente — complete o login manualmente no navegador."
            )
            input("Depois de logar manualmente, pressione Enter para continuar...")

        # Pequena espera para garantir que scripts armazenem tokens
        time.sleep(2)

        # 1) Cookies (inclui HttpOnly)
        cookies = context.cookies()
        # 2) localStorage & sessionStorage
        try:
            local_storage = page.evaluate(
                "() => { let o = {}; for (let i=0;i<localStorage.length;i++){ const k = localStorage.key(i); o[k]=localStorage.getItem(k);} return o; }"
            )
        except Exception:
            local_storage = {}

        try:
            session_storage = page.evaluate(
                "() => { let o = {}; for (let i=0;i<sessionStorage.length;i++){ const k = sessionStorage.key(i); o[k]=sessionStorage.getItem(k);} return o; }"
            )
        except Exception:
            session_storage = {}

        # 3) IndexedDB (pode ser pesado/omitir se não quiser)
        # indexed_db = extract_indexeddb(page)

        dump = {
            "url": page.url,
            "cookies": cookies,
            "localStorage": local_storage,
            "sessionStorage": session_storage,
            "timestamp": int(time.time()),
        }

        # grava em JSON
        OUTPUT_FILE.write_text(json.dumps(dump, indent=2, ensure_ascii=False))
        print(f"Session dump salvo em {OUTPUT_FILE.resolve()}")

        # fechar
        context.close()
        browser.close()


if __name__ == "__main__":
    main()