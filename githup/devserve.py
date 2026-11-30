"""Serve a built site locally, like ``python -m http.server``, but marked as not live.

Every response carries ``X-Robots-Tag: noindex, nofollow``, the header half of the "copies that are not
live never show up in search results" rule (the generated pages carry the matching ``<meta name="robots">``
in dev mode). GitHub Pages can't send headers, so this only applies to local copies.

Usage: ``python -m githup.devserve [--bind ADDRESS] [--directory DIR] [port]``
"""

from __future__ import annotations

import argparse
import functools
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer

ROBOTS = "noindex, nofollow"


class NoIndexHandler(SimpleHTTPRequestHandler):
    def end_headers(self):
        self.send_header("X-Robots-Tag", ROBOTS)
        super().end_headers()


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(prog="python -m githup.devserve", description=__doc__.splitlines()[0])
    p.add_argument("port", nargs="?", type=int, default=8000)
    p.add_argument("--bind", default="127.0.0.1", help="address to listen on (default: 127.0.0.1)")
    p.add_argument("--directory", default=".", help="folder to serve (default: the current one)")
    args = p.parse_args(argv)
    handler = functools.partial(NoIndexHandler, directory=args.directory)
    with ThreadingHTTPServer((args.bind, args.port), handler) as httpd:
        print(f"Serving {args.directory} on http://{args.bind}:{args.port}/ (X-Robots-Tag: {ROBOTS})", flush=True)
        try:
            httpd.serve_forever()
        except KeyboardInterrupt:
            pass
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
