"""Local-only static development server."""

import argparse
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

class Handler(SimpleHTTPRequestHandler):
    def end_headers(self):
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Referrer-Policy", "no-referrer")
        super().end_headers()

def main():
    parser = argparse.ArgumentParser(description="Bazh local web server")
    parser.add_argument("--directory", default=".")
    parser.add_argument("--port", type=int, default=8080)
    args = parser.parse_args()

    if not 1024 <= args.port <= 65535:
        parser.error("Port must be between 1024 and 65535.")

    directory = str(Path(args.directory).resolve())
    handler = partial(Handler, directory=directory)
    server = ThreadingHTTPServer(("127.0.0.1", args.port), handler)

    print("Bazh development server")
    print(f"Serving: {directory}")
    print(f"Local URL: http://127.0.0.1:{args.port}")
    print("Press CTRL+C to stop.")

    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nServer stopped.")
    finally:
        server.server_close()

if __name__ == "__main__":
    main()
