"""Verificação headless do ItemForge: editor, filtros, mochila/loja, JSON, biblioteca."""
import asyncio
import functools
import http.server
import json
import threading
from pathlib import Path

from playwright.async_api import async_playwright

ROOT = Path("/home/hatch/workspace/itemforge")
CHROME = "/home/hatch/workspace/mazora-run/chrome-headless-shell-linux64/chrome-headless-shell"
PORT = 8337
URL = f"http://127.0.0.1:{PORT}/index.html"

CHECKS = []


def check(name, ok, detail=""):
    CHECKS.append((name, ok, detail))
    print(("PASS " if ok else "FAIL ") + name + (f" — {detail}" if detail else ""))


def serve():
    handler = functools.partial(http.server.SimpleHTTPRequestHandler, directory=str(ROOT))
    httpd = http.server.ThreadingHTTPServer(("127.0.0.1", PORT), handler)
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    return httpd


async def state(page):
    return await page.evaluate("() => window.IF.getState()")


async def mascot_px(page):
    return await page.evaluate("""() => {
      const c = document.getElementById('mascot');
      const d = c.getContext('2d').getImageData(0,0,16,16).data;
      let n=0; for(let i=3;i<d.length;i+=4) if(d[i]>0) n++;
      return n; }""")


async def icon_hash(page, canvas_sel):
    return await page.evaluate("""(sel) => {
      const c = document.querySelector(sel);
      if(!c) return 'missing';
      const d = c.getContext('2d').getImageData(0,0,16,16).data;
      let h=0; for(let i=0;i<d.length;i++) h=(h*31+d[i])>>>0;
      return h; }""", canvas_sel)


async def main():
    serve()
    errors = []
    async with async_playwright() as pw:
        browser = await pw.chromium.launch(executable_path=CHROME, args=["--no-sandbox"])
        page = await browser.new_page(viewport={"width": 1600, "height": 1000})
        page.on("console", lambda m: errors.append(m.text) if m.type == "error" and "Failed to load resource" not in m.text else None)
        page.on("pageerror", lambda e: errors.append(str(e)))
        page.on("dialog", lambda d: asyncio.ensure_future(d.accept()))
        await page.goto(URL)
        await page.wait_for_timeout(600)

        # 1. conjunto de exemplo abre com 6 itens
        st = await state(page)
        check("conjunto de exemplo com 6 itens", st["itemCount"] == 6 and st["name"] == "Tesouros de Elarien",
              f"{st['itemCount']} itens, nome={st['name']}")
        check("exemplo tem 1 lendário e 2 raros",
              sum(1 for i in st["items"] if i["rarity"] == "lendario") == 1
              and sum(1 for i in st["items"] if i["rarity"] == "raro") == 2,
              str([(i["name"], i["rarity"]) for i in st["items"]]))

        # 2. mascote Lia desenhado (166 px opacos)
        px = await mascot_px(page)
        check("mascote Lia desenhado", px == 166, f"{px} pixels opacos")

        # 3. estatísticas batem
        stats = await page.locator("#statsBar").inner_text()
        check("estatísticas do exemplo", "6" in stats and "1185" in stats,
              stats.replace("\n", " | "))

        # 4. lista mostra 6 itens
        check("lista com 6 itens", await page.locator("#itemList .item").count() == 6)

        # 5. cada ícone desenha pixels e ícones diferentes têm hashes diferentes
        hashes = set()
        for i in range(6):
            h = await icon_hash(page, f"#itemList .item:nth-child({i+1}) canvas")
            hashes.add(h)
        check("ícones desenhados e distintos", len(hashes) == 6, f"{len(hashes)} hashes distintos")

        # 6. filtro por tipo
        await page.locator("#filterType").select_option("consumivel")
        await page.wait_for_timeout(200)
        check("filtro por tipo consumível", await page.locator("#itemList .item").count() == 1)
        await page.locator("#filterType").select_option("")
        # 7. filtro por raridade
        await page.locator("#filterRarity").select_option("lendario")
        await page.wait_for_timeout(200)
        check("filtro por raridade lendário", await page.locator("#itemList .item").count() == 1)
        await page.locator("#filterRarity").select_option("")
        # 8. busca por texto
        await page.locator("#searchBox").fill("poção")
        await page.wait_for_timeout(200)
        check("busca por 'poção'", await page.locator("#itemList .item").count() == 1)
        await page.locator("#searchBox").fill("")
        await page.wait_for_timeout(200)

        # 9. criar item novo
        await page.locator("#btnNewItem").click()
        await page.wait_for_timeout(200)
        st = await state(page)
        check("criar item novo", st["itemCount"] == 7 and st["items"][-1]["name"] == "Novo item",
              f"{st['itemCount']} itens")

        # 10. editar nome e atributos pelo formulário
        await page.locator("#f-name").fill("Adaga Sombria")
        await page.locator("#f-atk").fill("12")
        await page.locator("#f-price").fill("80")
        await page.wait_for_timeout(300)
        st = await state(page)
        check("editar nome/atributos", st["items"][-1]["name"] == "Adaga Sombria"
              and any(i["name"] == "Adaga Sombria" and i["price"] == 80 for i in st["items"]))

        # 11. trocar ícone altera o desenho
        h_before = await icon_hash(page, "#previewIcon")
        await page.locator("#iconGrid button:nth-child(3)").click()
        await page.wait_for_timeout(200)
        h_after = await icon_hash(page, "#previewIcon")
        check("trocar ícone altera o desenho", h_before != h_after, f"{h_before} -> {h_after}")

        # 12. trocar cor altera o desenho
        h_before = await icon_hash(page, "#previewIcon")
        await page.locator("#colorGrid button:nth-child(5)").click()
        await page.wait_for_timeout(200)
        h_after = await icon_hash(page, "#previewIcon")
        check("trocar cor altera o desenho", h_before != h_after, f"{h_before} -> {h_after}")

        # 13. duplicar item
        await page.locator("#btnDupItem").click()
        await page.wait_for_timeout(200)
        st = await state(page)
        check("duplicar item", st["itemCount"] == 8
              and sum(1 for i in st["items"] if i["name"] == "Adaga Sombria (cópia)") == 1,
              f"{st['itemCount']} itens")

        # 14. excluir item (dialog aceito)
        await page.locator("#btnDelItem").click()
        await page.wait_for_timeout(300)
        st = await state(page)
        check("excluir item", st["itemCount"] == 7, f"{st['itemCount']} itens")

        # 15. item aleatório
        await page.locator("#btnRandom").click()
        await page.wait_for_timeout(200)
        st = await state(page)
        check("item aleatório criado", st["itemCount"] == 8, f"{st['itemCount']} itens")

        # ---------- Mochila / Loja ----------
        await page.locator("#btnBag").click()
        await page.wait_for_timeout(300)
        st = await state(page)
        check("mochila abre com 500 ouro", st["gold"] == 500 and st["bagCount"] == 0,
              f"ouro={st['gold']}")
        check("loja lista os 8 itens", await page.locator("#shopList .shopitem").count() == 8)

        # 16. comprar poção (25 ouro, empilhável)
        await page.locator("#shopList .shopitem:nth-child(2) button").click()
        await page.wait_for_timeout(200)
        st = await state(page)
        check("comprar poção: 500 -> 475 ouro", st["gold"] == 475 and st["bag"].get("i2") == 1,
              f"ouro={st['gold']}, bag={st['bag']}")
        # 17. comprar de novo (empilha)
        await page.locator("#shopList .shopitem:nth-child(2) button").click()
        await page.wait_for_timeout(200)
        st = await state(page)
        check("poção empilha ×2", st["bag"].get("i2") == 2 and st["gold"] == 450)

        # 18. comprar espada (120 ouro, única) e equipar
        await page.locator("#shopList .shopitem:nth-child(1) button").click()
        await page.wait_for_timeout(200)
        st = await state(page)
        check("comprar espada única", st["gold"] == 330 and st["bag"].get("i1") == 1)
        buy_again = await page.locator("#shopList .shopitem:nth-child(1) button").is_disabled()
        check("espada única não pode comprar 2x", buy_again)
        await page.locator("#bagList .bagrow:nth-child(2) button:has-text('Equipar')").click()
        await page.wait_for_timeout(200)
        st = await state(page)
        check("equipar espada soma ATQ 18", st["equipped"]["arma"] == "i1" and st["totals"]["atk"] == 18,
              str(st["totals"]))

        # 19. usar poção (consome 1, mostra efeito)
        await page.locator("#bagList .bagrow:nth-child(1) button:has-text('Usar')").click()
        await page.wait_for_timeout(200)
        st = await state(page)
        check("usar poção consome 1 unidade", st["bag"].get("i2") == 1, f"bag={st['bag']}")

        # 20. vender poção restante (metade do preço: 12 ouro)
        await page.locator("#bagList .bagrow:nth-child(1) button:has-text('Vender')").click()
        await page.wait_for_timeout(200)
        st = await state(page)
        check("vender poção: +12 ouro", st["gold"] == 342 and "i2" not in st["bag"],
              f"ouro={st['gold']}")

        # 21. reiniciar mochila
        await page.locator("#btnResetBag").click()
        await page.wait_for_timeout(200)
        st = await state(page)
        check("reiniciar mochila: 500 ouro, vazia", st["gold"] == 500 and st["bagCount"] == 0
              and st["equipped"]["arma"] is None)

        # ---------- JSON ----------
        await page.locator("#btnBackEditor").click()
        await page.wait_for_timeout(300)
        async with page.expect_download() as dl_info:
            await page.locator("#btnExport").click()
        dl = await dl_info.value
        path = "/tmp/itemforge-export.json"
        await dl.save_as(path)
        data = json.loads(Path(path).read_text())
        check("export JSON real e válido", data.get("app") == "itemforge" and len(data["items"]) == 8,
              f"{len(data['items'])} itens no JSON")

        # 22. importar JSON de outro app é rejeitado sem alterar nada
        before = await state(page)
        await page.set_input_files("#importFile", "/tmp/itemforge-other.json")
        await page.wait_for_timeout(400)
        st = await state(page)
        check("JSON de outro app rejeitado", st["itemCount"] == before["itemCount"]
              and st["name"] == before["name"])
        toast = await page.locator("#toast").inner_text()
        check("toast explica a rejeição", "não é do ItemForge" in toast, toast)

        # 23. texto que não é JSON é rejeitado
        await page.set_input_files("#importFile", "/tmp/itemforge-bad.txt")
        await page.wait_for_timeout(400)
        st = await state(page)
        check("texto não-JSON rejeitado", st["itemCount"] == before["itemCount"])

        # 24. importar JSON válido cria o conjunto
        await page.set_input_files("#importFile", "/tmp/itemforge-valid.json")
        await page.wait_for_timeout(400)
        st = await state(page)
        check("import válido cria conjunto", st["name"] == "Kit do Aventureiro" and st["itemCount"] == 2,
              f"nome={st['name']}, itens={st['itemCount']}")

        # 25. biblioteca salva e sobrevive a reload
        await page.locator("#libName").fill("Meu kit")
        await page.locator("#btnSaveLib").click()
        await page.wait_for_timeout(200)
        lib_txt = await page.locator("#libraryList").inner_text()
        check("biblioteca salva conjunto", "Meu kit" in lib_txt, lib_txt[:100])

        # 26. autosave sobrevive a reload
        await page.reload()
        await page.wait_for_timeout(600)
        st = await state(page)
        check("autosave sobrevive a reload", st["name"] == "Kit do Aventureiro" and st["itemCount"] == 2,
              f"nome={st['name']}")

        # 27. novo conjunto
        await page.locator("#btnNewSet").click()
        await page.wait_for_timeout(200)
        st = await state(page)
        check("novo conjunto criado vazio", st["name"] == "Novo conjunto" and st["itemCount"] == 0)

        # 28. layout sem overflow em 390 px
        await page.set_viewport_size({"width": 390, "height": 844})
        await page.wait_for_timeout(300)
        overflow = await page.evaluate("() => document.documentElement.scrollWidth - document.documentElement.clientWidth")
        check("sem overflow horizontal em 390 px", overflow == 0, f"overflow={overflow}px")
        await page.locator("#btnBag").click()
        await page.wait_for_timeout(300)
        overflow2 = await page.evaluate("() => document.documentElement.scrollWidth - document.documentElement.clientWidth")
        check("mochila sem overflow em 390 px", overflow2 == 0, f"overflow={overflow2}px")

        # 29. zero erros de JS
        check("zero erros de JS", len(errors) == 0, "; ".join(errors[:3]))

        await browser.close()

    passed = sum(1 for _, ok, _ in CHECKS if ok)
    print(f"\n{passed}/{len(CHECKS)} checks OK — erros de JS: {len(errors)}")
    if passed != len(CHECKS):
        raise SystemExit(1)
    print("TUDO OK — zero erros de JS")


if __name__ == "__main__":
    # arquivos de teste de importação
    Path("/tmp/itemforge-other.json").write_text(json.dumps({"app": "questforge", "version": "1.0.0", "name": "X", "items": []}))
    Path("/tmp/itemforge-bad.txt").write_text("isto não é json {")
    Path("/tmp/itemforge-valid.json").write_text(json.dumps({
        "app": "itemforge", "version": "1.0.0", "name": "Kit do Aventureiro", "counter": 3,
        "gold": 100, "bag": {}, "equipped": {"arma": None, "armadura": None},
        "items": [
            {"id": "k1", "name": "Machado de Ferro", "desc": "Pesado e confiável.", "type": "arma",
             "rarity": "incomum", "atk": 10, "def": 0, "hp": 0, "mana": 0, "spd": 0, "price": 60,
             "weight": 3, "stack": False, "effect": "", "icon": "espada", "color": "#f76b15"},
            {"id": "k2", "name": "Poção de Mana", "desc": "Recupera energia.", "type": "consumivel",
             "rarity": "comum", "atk": 0, "def": 0, "hp": 0, "mana": 0, "spd": 0, "price": 20,
             "weight": 0.5, "stack": True, "effect": "Recupera 40 de mana", "icon": "pocao", "color": "#2dd4ff"}
        ]}))
    asyncio.run(main())
