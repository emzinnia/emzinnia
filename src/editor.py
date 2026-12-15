"""Loopback-only offline card editor. Changes are downloaded, never auto-saved."""

import json
from http.server import BaseHTTPRequestHandler, HTTPServer
from io import BytesIO
from pathlib import Path

import yaml

from config import ROOT, validate
from pokemon import PokemonFetcher
from renderer import render


class Editor(BaseHTTPRequestHandler):
    def respond(self, kind, data, status=200):
        self.send_response(status)
        self.send_header("Content-Type", kind)
        self.send_header("Content-Length", str(len(data)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        if self.path == "/":
            self.respond(
                "text/html; charset=utf-8", Path(__file__).with_name("editor.html").read_bytes()
            )
        elif self.path == "/config":
            self.respond("text/plain; charset=utf-8", (ROOT / "config.yaml").read_bytes())
        else:
            self.send_error(404)

    def do_POST(self):
        if (
            self.headers.get("Origin") != f"http://127.0.0.1:{self.server.server_port}"
            or self.path != "/preview"
        ):
            return self.send_error(403)
        try:
            length = int(self.headers["Content-Length"])
            if not 0 < length <= 16384:
                raise ValueError("Use a config under 16 KB")
            request = json.loads(self.rfile.read(length))
            c = validate(yaml.safe_load(request["yaml"]))
            if request["layout"]:
                c["layout"] = request["layout"]
            if request["season"]:
                c["season"] = request["season"]
            s = json.loads((ROOT / "fixtures/stats.json").read_text())
            sprites = PokemonFetcher().get_team_sprites(validate(c)["pokemon_team"], True)
            card = render(c, s, sprites, request["light"])
            data = BytesIO()
            card.paint(card.im).save(data, "PNG")
            import base64

            self.respond(
                "application/json",
                json.dumps(
                    {
                        "image": base64.b64encode(data.getvalue()).decode(),
                        "yaml": yaml.safe_dump(c, sort_keys=False, allow_unicode=True),
                    }
                ).encode(),
            )
        except (ValueError, KeyError, TypeError, yaml.YAMLError, OSError) as exc:
            self.respond("text/plain; charset=utf-8", str(exc).encode(), 400)


if __name__ == "__main__":
    with HTTPServer(("127.0.0.1", 8765), Editor) as server:
        print("http://127.0.0.1:8765", flush=True)
        server.serve_forever()
