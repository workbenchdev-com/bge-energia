"""Servidor local com URLs limpas (/servicos -> servicos.html), igual à Vercel.
Uso: python serve.py [porta]"""
import http.server
import os
import sys
from pathlib import Path

RAIZ = Path(__file__).parent
PORTA = int(sys.argv[1]) if len(sys.argv) > 1 else 5520


class Handler(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *a, **kw):
        super().__init__(*a, directory=str(RAIZ), **kw)

    def translate_path(self, path):
        caminho = super().translate_path(path)
        if not os.path.exists(caminho) and os.path.exists(caminho + ".html"):
            return caminho + ".html"
        return caminho


print(f"BGE Energia em http://localhost:{PORTA}")
http.server.ThreadingHTTPServer(("", PORTA), Handler).serve_forever()
