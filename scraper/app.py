"""
Flask API that wraps the BLL Compras Playwright scraper.

Endpoints:
    POST /search   — run a search with optional filters
    GET  /health   — liveness check

Example request:
    curl -X POST http://localhost:5001/search \
         -H "Content-Type: application/json" \
         -d '{"orgao": "Prefeitura", "numero": "", "situacao": "Em Andamento"}'
"""
import asyncio
import logging

from flask import Flask, request, jsonify, Response

from scraper import search_bll
from config import FLASK_PORT, FLASK_DEBUG

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(name)s: %(message)s",
)
logger = logging.getLogger(__name__)

app = Flask(__name__)


@app.post("/search")
def search() -> tuple[Response, int] | Response:
    """
    Run a BLL Compras public process search.

    Request body (JSON, all fields optional):
        {
            "orgao":    "Prefeitura de ...",   // órgão / entity name
            "numero":   "001/2024",            // process number
            "situacao": "Em Andamento"         // dropdown label or value
        }

    Response (200):
        {
            "results": [ { "Número": "...", "Órgão": "...", ... }, ... ],
            "count":   5
        }

    Response (400) — missing/invalid body:
        { "error": "..." }

    Response (500) — scraper failure:
        { "error": "..." }
    """
    body = request.get_json(silent=True) or {}

    orgao    = str(body.get("orgao",    "")).strip()
    numero   = str(body.get("numero",   "")).strip()
    situacao = str(body.get("situacao", "")).strip()

    logger.info(
        "Search request — orgao=%r numero=%r situacao=%r",
        orgao, numero, situacao,
    )

    try:
        result = asyncio.run(search_bll(orgao, numero, situacao))
        return jsonify(result)
    except Exception as exc:
        logger.exception("Scraper error")
        return jsonify({"error": str(exc)}), 500


@app.get("/health")
def health() -> Response:
    return jsonify({"status": "ok"})


@app.errorhandler(404)
def not_found(e) -> tuple[Response, int]:
    return jsonify({"error": "not found"}), 404


@app.errorhandler(405)
def method_not_allowed(e) -> tuple[Response, int]:
    return jsonify({"error": "method not allowed"}), 405


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=FLASK_PORT, debug=FLASK_DEBUG)
