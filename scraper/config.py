import os
from dotenv import load_dotenv

load_dotenv()

# Target URL
BASE_URL = "https://bllcompras.com/process/processsearchpublic?param1=1"

# Flask
FLASK_PORT = int(os.getenv("PORT", "5001"))
FLASK_DEBUG = os.getenv("FLASK_DEBUG", "false").lower() == "true"

# Playwright behavior
HEADLESS = os.getenv("HEADLESS", "true").lower() == "true"
BROWSER_TIMEOUT_MS = int(os.getenv("BROWSER_TIMEOUT_MS", "30000"))
ACTION_TIMEOUT_MS = int(os.getenv("ACTION_TIMEOUT_MS", "10000"))
RESULTS_TIMEOUT_MS = int(os.getenv("RESULTS_TIMEOUT_MS", "20000"))

# Impersonate a real browser to reduce bot-detection risk
USER_AGENT = (
    "Mozilla/5.0 (X11; Linux x86_64) "
    "AppleWebKit/537.36 (KHTML, like Gecko) "
    "Chrome/124.0.0.0 Safari/537.36"
)

VIEWPORT = {"width": 1280, "height": 800}

# ---------------------------------------------------------------------------
# Multi-fallback selector lists — tried in order until a visible element is
# found. BLL Compras is ASP.NET-based; IDs can be long/generated, so we
# prefer attribute-contains and label-adjacent selectors for resilience.
# ---------------------------------------------------------------------------

ORGAO_SELECTORS = [
    'input[placeholder*="rgão"]',
    'input[placeholder*="rgao"]',
    'input[id*="orgao" i]',
    'input[id*="organ" i]',
    'input[name*="orgao" i]',
    'label:has-text("rgão") ~ input',
    'label:has-text("rgao") ~ input',
    'td:has-text("rgão") input',
]

NUMERO_SELECTORS = [
    'input[placeholder*="mero"]',
    'input[placeholder*="úmero"]',
    'input[id*="numero" i]',
    'input[id*="number" i]',
    'input[name*="numero" i]',
    'label:has-text("mero") ~ input',
    'td:has-text("mero") input',
]

SITUACAO_SELECTORS = [
    'select[id*="situacao" i]',
    'select[id*="situac" i]',
    'select[name*="situacao" i]',
    'select[name*="situac" i]',
    'label:has-text("itua") ~ select',
    'td:has-text("itua") select',
    'select[id*="status" i]',
]

SEARCH_BUTTON_SELECTORS = [
    'button:has-text("Pesquisar")',
    'input[type="submit"][value*="Pesquisar"]',
    'a:has-text("Pesquisar")',
    'button[id*="pesquisar" i]',
    'input[type="button"][value*="Pesquisar"]',
    'button:has-text("Buscar")',
    'input[type="submit"][value*="Buscar"]',
]

# Selectors for the results container — checked in order
RESULTS_TABLE_SELECTORS = [
    "table tbody tr",
    ".grid tbody tr",
    "[id*='grid' i] tbody tr",
    "[id*='result' i] tbody tr",
    "[id*='lista' i] tbody tr",
    "table tr:not(:first-child)",
]

# Selectors for result table headers
HEADER_SELECTORS = [
    "table thead th",
    "table thead td",
    "table tr:first-child th",
    "table tr:first-child td",
    ".grid thead th",
]
