"""Run the app with a real web server (waitress):  python serve.py

Use this for the tunnel and for hosting. Use run.py while you are writing code.
Set HOST and PORT if the hosting company asks for something different.
"""

import os

from waitress import serve

from app import create_app

if __name__ == "__main__":
    host = os.getenv("HOST", "127.0.0.1")
    port = int(os.getenv("PORT", "8000"))
    print(f"Smart Choice Menu is running at http://{host}:{port}  (Ctrl+C to stop)")
    serve(create_app(), host=host, port=port, threads=8)
