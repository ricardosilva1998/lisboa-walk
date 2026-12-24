"""The project's page server, for `npm start` and every browser test: python3 tools/serve.py <port> [folder]
Like `python3 -m http.server`, but 128 requests may wait instead of 5: on a busy Mac the usual one drops files (ERR_CONNECTION_RESET)."""
import functools, http.server, sys
http.server.ThreadingHTTPServer.request_queue_size = 128
http.server.ThreadingHTTPServer(('127.0.0.1', int(sys.argv[1])), functools.partial(http.server.SimpleHTTPRequestHandler, directory=sys.argv[2] if len(sys.argv) > 2 else '.')).serve_forever()
