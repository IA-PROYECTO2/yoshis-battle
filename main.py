import os

import webview

from controlador.controller import Api

if os.environ.get("YOSHI_DEV") == "1":
    url = "http://localhost:5173"
else:
    url = "vista/dist/index.html"

webview.create_window("Yoshi's battle", url, js_api=Api())
webview.start()
