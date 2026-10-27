"""CLI entry point for running Haulitz with `python -m haulitz`."""

import uvicorn
from haulitz.config import settings

def main():
    uvicorn.run("haulitz.main:app", host=settings.host, port=settings.port, reload=True)

if __name__ == "__main__":
    main()
