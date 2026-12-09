#!/usr/bin/env python3
"""Embute CSS e JS locais em arquivos HTML do workspace de estudo.

Troca <link rel="stylesheet" href="../assets/x.css"> por <style> e
<script src="../assets/x.js"></script> por <script> inline, para a lição
abrir pronta em qualquer navegador, sem depender de arquivos externos.
Links remotos (http/https) ficam como estão. Idempotente.

Uso: inline_assets.py arquivo.html [outro.html ...]
"""
import re
import sys
from pathlib import Path

LINK = re.compile(r'<link\b[^>]*rel=["\']stylesheet["\'][^>]*>', re.I)
SCRIPT = re.compile(r'<script\b[^>]*\bsrc=["\']([^"\']+)["\'][^>]*>\s*</script>', re.I)
HREF = re.compile(r'href=["\']([^"\']+)["\']', re.I)


def local(base: Path, ref: str):
    if re.match(r'^(https?:)?//', ref):
        return None
    p = (base / ref).resolve()
    if not p.is_file():
        sys.exit(f"ERRO: asset não encontrado: {ref} (de {base})")
    return p


def inline(html_path: Path) -> int:
    base = html_path.parent
    text = html_path.read_text(encoding="utf-8")
    count = 0

    def css(m):
        nonlocal count
        h = HREF.search(m.group(0))
        p = h and local(base, h.group(1))
        if not p:
            return m.group(0)
        count += 1
        return f'<style data-inlined="{h.group(1)}">\n{p.read_text(encoding="utf-8")}\n</style>'

    def js(m):
        nonlocal count
        p = local(base, m.group(1))
        if not p:
            return m.group(0)
        count += 1
        body = p.read_text(encoding="utf-8").replace("</script", "<\\/script")
        return f'<script data-inlined="{m.group(1)}">\n{body}\n</script>'

    text = LINK.sub(css, text)
    text = SCRIPT.sub(js, text)
    html_path.write_text(text, encoding="utf-8")
    return count


if __name__ == "__main__":
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    for arg in sys.argv[1:]:
        n = inline(Path(arg))
        print(f"{arg}: {n} asset(s) embutido(s)")
