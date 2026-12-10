#!/usr/bin/env python3
"""
HTTP Range-enabled Live Preview Server bound to 0.0.0.0:8000
so the user can smoothly stream, scrub, and download the 1080p MP4 in the browser.
"""
import os
import re
from http.server import HTTPServer, SimpleHTTPRequestHandler

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


class RangeRequestHandler(SimpleHTTPRequestHandler):
    def translate_path(self, path):
        if path in ("/", "/index.html"):
            return os.path.join(ROOT, "viewer", "index.html")
        return super().translate_path(path)

    def end_headers(self):
        self.send_header("Accept-Ranges", "bytes")
        self.send_header("Access-Control-Allow-Origin", "*")
        super().end_headers()

    def send_head(self):
        path = self.translate_path(self.path)
        if not os.path.isfile(path):
            return super().send_head()

        range_header = self.headers.get("Range")
        if not range_header:
            return super().send_head()

        size = os.path.getsize(path)
        m = re.match(r"bytes=(\d+)-(\d*)", range_header)
        if not m:
            return super().send_head()

        start = int(m.group(1))
        end = int(m.group(2)) if m.group(2) else size - 1
        end = min(end, size - 1)
        if start >= size or start > end:
            self.send_error(416, "Requested Range Not Satisfiable")
            return None

        self.range_slice = (start, end)
        self.send_response(206)
        ctype = self.guess_type(path)
        self.send_header("Content-type", ctype)
        self.send_header("Content-Range", f"bytes {start}-{end}/{size}")
        self.send_header("Content-Length", str(end - start + 1))
        self.end_headers()
        f = open(path, "rb")
        f.seek(start)
        return f

    def copyfile(self, source, outputfile):
        rng = getattr(self, "range_slice", None)
        if rng is None:
            return super().copyfile(source, outputfile)
        start, end = rng
        remaining = end - start + 1
        bufsize = 64 * 1024
        while remaining > 0:
            chunk = source.read(min(bufsize, remaining))
            if not chunk:
                break
            outputfile.write(chunk)
            remaining -= len(chunk)
        self.range_slice = None


if __name__ == "__main__":
    os.chdir(ROOT)
    server = HTTPServer(("0.0.0.0", 8000), RangeRequestHandler)
    print("Serving Economics Unlocked video studio on http://0.0.0.0:8000", flush=True)
    server.serve_forever()
