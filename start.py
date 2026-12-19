from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from functools import partial
from build import ROOT, DIST, build


class Handler(SimpleHTTPRequestHandler):
    def translate_path(self, path):
        url = path.split('?')[0]
        if url in ('/id1/pak0.pak', '/id1/pak1.pak'):
            return str(ROOT / url[1:])
        return super().translate_path(path)


if __name__ == '__main__':
    if not (DIST / 'index.html').is_file():
        build()
    with ThreadingHTTPServer(('127.0.0.1', 8083), partial(Handler, directory=DIST)) as server:
        print('Quake: http://127.0.0.1:8083/', flush=True)
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass
