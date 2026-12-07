# FirstStep — Fresher Job Feed

A small Python WSGI application serving a mobile-first HTML/CSS/JavaScript frontend and a JSON API backed by `data/jobs.json`.

## Run locally

```bash
python -m jobfeed.api
```

Open http://127.0.0.1:8000. The API is available at http://127.0.0.1:8000/jobs.

## Run tests

```bash
pip install pytest
python -m pytest -q
```

## Production deployment (Render)

This repository includes `render.yaml`. Push the project to GitHub, then in Render choose **New + → Blueprint** and select the repository. Render will use the configuration to install dependencies and start the WSGI app with Gunicorn.

The frontend calls `/jobs` on the same host, so no localhost URL or separate CORS setup is needed.
