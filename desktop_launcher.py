"""Local desktop entry point, shared by native launchers and source edition."""
import os
import sys
from pathlib import Path
ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
import logging
import tempfile
import threading
import webbrowser
from http.server import ThreadingHTTPServer
import app


def main():
    log = Path(tempfile.gettempdir()) / 'portcraft-desktop.log'
    stream = log.open('a', encoding='utf-8', buffering=1)
    sys.stdout = sys.stderr = stream
    os.environ.setdefault('PORTCRAFT_CLASSICS', str(ROOT / 'collection'))
    app.ROOT = ROOT
    # Bind an OS-assigned free port, avoiding collisions with other local apps.
    server = ThreadingHTTPServer(('127.0.0.1', 0), app.Handler)
    address = f'http://127.0.0.1:{server.server_port}/'
    print('PortCraft:', address)
    threading.Timer(0.5, lambda: webbrowser.open(address)).start()
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()


if __name__ == '__main__':
    try:
        main()
    except Exception:
        logging.exception('PortCraft no pudo arrancar')
        raise
