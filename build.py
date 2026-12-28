"""Gera index.html (o app instalável) a partir de app.html. Uso: python3 build.py

- app.html é a fonte única: abre direto no navegador para testar e serve de prévia.
- O nome e a cor vêm de manifest.webmanifest; a versão, de APP_VERSION em app.html.
- O nome do cache offline em sw.js é atualizado com a versão: sem isso o celular
  pode continuar mostrando a versão antiga.
"""
import json
import re
from pathlib import Path

root = Path(__file__).parent
app = (root / "app.html").read_text(encoding="utf-8")
manifest = json.loads((root / "manifest.webmanifest").read_text(encoding="utf-8"))
m = re.search(r"var APP_VERSION\s*=\s*'([^']+)'", app)
if not m:
    raise SystemExit("app.html precisa de var APP_VERSION='x.y.z'")
version = m.group(1)
slug = re.sub(r"[^a-z0-9]+", "-", manifest.get("short_name", "app").lower()).strip("-")

head = f"""<!doctype html>
<html lang="{manifest.get('lang', 'pt-BR')}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<meta name="theme-color" content="{manifest.get('theme_color', '#111111')}">
<meta name="apple-mobile-web-app-capable" content="yes">
<meta name="mobile-web-app-capable" content="yes">
<meta name="apple-mobile-web-app-status-bar-style" content="black-translucent">
<meta name="apple-mobile-web-app-title" content="{manifest.get('short_name', 'App')}">
<link rel="manifest" href="manifest.webmanifest">
<link rel="icon" href="icons/icon.svg" type="image/svg+xml">
<link rel="apple-touch-icon" href="icons/icon-180.png?v={version}">
</head>
<body>
"""
tail = """
<script>
// iPhone, app na Tela de Início (defeito do iOS 26, bugs.webkit.org 301994): com a barra de status
// translúcida, a janela vem mais curta que a tela e o que passa dela não é desenhado. Duas defesas:
// 1. html com a altura da tela (min-height no app.html): o iOS cresce a janela até o fim.
//    Confirmado num iPhone de 402x874 em 27/12/2026.
// 2. se ela continuar curta, o app cabe nela e dispensa a margem inferior (classe .curta).
(function () {
  var root = document.documentElement, probe = document.createElement('i');
  probe.style.cssText = 'position:fixed;visibility:hidden;width:0;height:0;padding-top:env(safe-area-inset-top,0px)';
  document.body.appendChild(probe);
  function fit() {
    var portrait = matchMedia('(orientation: portrait)').matches;
    var sh = portrait ? Math.max(screen.width, screen.height) : Math.min(screen.width, screen.height);
    var short = !!navigator.standalone && sh > window.innerHeight + 1 && parseFloat(getComputedStyle(probe).paddingTop) > 0;
    root.classList.toggle('curta', short);
  }
  fit();
  window.addEventListener('resize', fit);
  window.addEventListener('orientationchange', function () { setTimeout(fit, 300); });
})();
if ('serviceWorker' in navigator) {
  window.addEventListener('load', function () { navigator.serviceWorker.register('sw.js').catch(function () {}); });
}
</script>
</body>
</html>
"""
(root / "index.html").write_text(head + app + tail, encoding="utf-8")
sw = (root / "sw.js").read_text(encoding="utf-8")
sw = re.sub(r"const CACHE = '[^']*';", f"const CACHE = '{slug}-{version}';", sw)
(root / "sw.js").write_text(sw, encoding="utf-8")
print(f"index.html gerado · versão {version} · cache {slug}-{version}")
