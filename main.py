"""Entry point for running the GanMa senior assistant app."""

from __future__ import annotations

import os

import uvicorn
from dotenv import load_dotenv

from app.routes import create_app

load_dotenv()
app = create_app()


def main() -> None:
    host = (os.getenv("HOST") or "").strip() or "127.0.0.1"
    raw_port = (os.getenv("PORT") or "").strip() or "8000"
    port = int(raw_port)
    print(f"GanMa is running at http://{host}:{port}")
    uvicorn.run("main:app", host=host, port=port, reload=False)


if __name__ == "__main__":
    main()
#deploying app 