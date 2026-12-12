"""Servidor local del front-end demo de HORECA AI Service (solo biblioteca estándar).

Sirve los archivos estáticos de esta carpeta y reenvía todo lo que empiece por
/api/ a la API FastAPI (por omisión http://127.0.0.1:8000). Así el navegador no
choca con CORS y la API no necesita cambios.

Uso:
    python servidor.py                      # front en http://127.0.0.1:5173
    python servidor.py --puerto 5500
    python servidor.py --api http://127.0.0.1:8000
    set API_URL=http://otra-maquina:8000 && python servidor.py   (Windows)
"""

from __future__ import annotations

import argparse
import http.server
import os
import socketserver
import sys
import urllib.error
import urllib.request
import webbrowser
from functools import partial

CARPETA = os.path.dirname(os.path.abspath(__file__))


class Manejador(http.server.SimpleHTTPRequestHandler):
    api_url = "http://127.0.0.1:8000"

    def log_message(self, formato, *args):  # salida corta en consola
        sys.stdout.write("  %s %s\n" % (self.command, formato % args))

    def _proxy(self):
        destino = self.api_url.rstrip("/") + self.path[len("/api"):]
        largo = int(self.headers.get("Content-Length") or 0)
        cuerpo = self.rfile.read(largo) if largo else None
        cabeceras = {"Accept": "application/json"}
        if self.headers.get("Content-Type"):
            cabeceras["Content-Type"] = self.headers["Content-Type"]
        peticion = urllib.request.Request(destino, data=cuerpo, headers=cabeceras, method=self.command)
        try:
            with urllib.request.urlopen(peticion, timeout=15) as resp:
                self._responder(resp.status, resp.read(), resp.headers.get("Content-Type"))
        except urllib.error.HTTPError as err:
            self._responder(err.code, err.read(), err.headers.get("Content-Type"))
        except OSError:
            # 502 + cabecera especial: el front sabe que la API no está levantada y usa datos simulados.
            self._responder(
                502,
                b'{"codigo":"api_no_disponible","mensaje":"No se pudo contactar a la API."}',
                "application/json",
                extra={"X-Horeca-Proxy": "api-caida"},
            )

    def _responder(self, estado, cuerpo, tipo, extra=None):
        self.send_response(estado)
        self.send_header("Content-Type", tipo or "application/json")
        self.send_header("Content-Length", str(len(cuerpo)))
        self.send_header("Cache-Control", "no-store")
        for k, v in (extra or {}).items():
            self.send_header(k, v)
        self.end_headers()
        self.wfile.write(cuerpo)

    def do_GET(self):
        if self.path.startswith("/api/"):
            return self._proxy()
        if self.path.startswith("/__config"):
            return self._responder(200, ('{"api_url":"%s"}' % self.api_url).encode(), "application/json")
        return super().do_GET()

    def do_POST(self):
        if self.path.startswith("/api/"):
            return self._proxy()
        self.send_error(405)

    def end_headers(self):
        if not self.path.startswith("/api/"):
            self.send_header("Cache-Control", "no-store")
        super().end_headers()


class Servidor(socketserver.ThreadingMixIn, http.server.HTTPServer):
    daemon_threads = True
    allow_reuse_address = True


def main():
    parser = argparse.ArgumentParser(description="Front-end demo HORECA AI Service")
    parser.add_argument("--puerto", type=int, default=int(os.environ.get("PUERTO", 5173)))
    parser.add_argument("--api", default=os.environ.get("API_URL", "http://127.0.0.1:8000"))
    parser.add_argument("--sin-navegador", action="store_true")
    args = parser.parse_args()

    Manejador.api_url = args.api
    manejador = partial(Manejador, directory=CARPETA)
    with Servidor(("127.0.0.1", args.puerto), manejador) as srv:
        url = f"http://127.0.0.1:{args.puerto}"
        print(f"\n  HORECA AI Service · Front demo")
        print(f"  Front:  {url}")
        print(f"  API:    {args.api}  (reenviada en {url}/api/...)")
        print("  Ctrl+C para detener\n")
        if not args.sin_navegador:
            webbrowser.open(url)
        try:
            srv.serve_forever()
        except KeyboardInterrupt:
            print("\n  Detenido.")


if __name__ == "__main__":
    main()
