"""
Playwright-based async scraper for BLL Compras public process search.

Usage (standalone test):
    python scraper.py --orgao "Prefeitura" --numero "" --situacao "Todos"
"""
import asyncio
import logging
from playwright.async_api import async_playwright, Page, Locator, TimeoutError as PWTimeout

from config import (
    BASE_URL,
    HEADLESS,
    BROWSER_TIMEOUT_MS,
    ACTION_TIMEOUT_MS,
    RESULTS_TIMEOUT_MS,
    USER_AGENT,
    VIEWPORT,
    ORGAO_SELECTORS,
    NUMERO_SELECTORS,
    SITUACAO_SELECTORS,
    SEARCH_BUTTON_SELECTORS,
    RESULTS_TABLE_SELECTORS,
    HEADER_SELECTORS,
)

logger = logging.getLogger(__name__)


async def _find_element(page: Page, selectors: list[str]) -> Locator | None:
    """Try each selector in order; return the first visible element found."""
    for sel in selectors:
        try:
            loc = page.locator(sel).first
            await loc.wait_for(state="visible", timeout=ACTION_TIMEOUT_MS)
            logger.debug("Matched selector: %s", sel)
            return loc
        except PWTimeout:
            continue
        except Exception as exc:
            logger.debug("Selector %s error: %s", sel, exc)
            continue
    return None


async def _fill_orgao(page: Page, orgao: str) -> None:
    """Fill the órgão field and handle possible autocomplete dropdown."""
    el = await _find_element(page, ORGAO_SELECTORS)
    if el is None:
        logger.warning("Could not locate órgão field — skipping")
        return

    await el.clear()
    await el.type(orgao, delay=50)  # type() triggers input events for autocomplete

    # Wait briefly for autocomplete suggestions and click the first one if present
    try:
        autocomplete_item = page.locator(
            '[class*="autocomplete"] li, [class*="ui-menu-item"], [class*="suggestion"]'
        ).first
        await autocomplete_item.wait_for(state="visible", timeout=2500)
        await autocomplete_item.click()
        logger.debug("Clicked autocomplete suggestion for órgão")
    except PWTimeout:
        pass  # No autocomplete — plain text input, that's fine


async def _fill_numero(page: Page, numero: str) -> None:
    el = await _find_element(page, NUMERO_SELECTORS)
    if el is None:
        logger.warning("Could not locate número field — skipping")
        return
    await el.clear()
    await el.fill(numero)


async def _select_situacao(page: Page, situacao: str) -> None:
    el = await _find_element(page, SITUACAO_SELECTORS)
    if el is None:
        logger.warning("Could not locate situação select — skipping")
        return

    # Try matching by visible label first, then by value
    for strategy in ("label", "value"):
        try:
            if strategy == "label":
                await el.select_option(label=situacao)
            else:
                await el.select_option(value=situacao)
            logger.debug("Selected situação '%s' by %s", situacao, strategy)
            return
        except Exception:
            continue

    logger.warning("Could not select situação '%s'", situacao)


async def _click_search(page: Page) -> None:
    btn = await _find_element(page, SEARCH_BUTTON_SELECTORS)
    if btn is None:
        raise RuntimeError("Pesquisar button not found on the page")
    await btn.click()


async def _get_headers(page: Page) -> list[str]:
    """Extract column headers from the results table."""
    for sel in HEADER_SELECTORS:
        headers = await page.locator(sel).all_text_contents()
        headers = [h.strip() for h in headers if h.strip()]
        if headers:
            return headers
    return []


async def _extract_results(page: Page) -> list[dict]:
    """Parse the results table into a list of row dicts."""
    headers = await _get_headers(page)
    rows: list[dict] = []

    for sel in RESULTS_TABLE_SELECTORS:
        row_locs = page.locator(sel)
        count = await row_locs.count()
        if count == 0:
            continue

        for i in range(count):
            cells = await row_locs.nth(i).locator("td").all_text_contents()
            cells = [c.strip() for c in cells]
            if not any(cells):  # skip blank rows
                continue

            if headers and len(headers) == len(cells):
                rows.append(dict(zip(headers, cells)))
            else:
                rows.append({"cells": cells})

        if rows:
            break  # found results with the first working selector

    return rows


async def _wait_for_results(page: Page) -> None:
    """Wait until the page stops loading and a results indicator appears."""
    try:
        await page.wait_for_load_state("networkidle", timeout=RESULTS_TIMEOUT_MS)
    except PWTimeout:
        logger.warning("networkidle timeout — proceeding to extract anyway")

    # If there's a loading spinner, wait for it to disappear
    try:
        spinner = page.locator('[class*="loading"], [class*="spinner"], [id*="loading"]').first
        await spinner.wait_for(state="hidden", timeout=5000)
    except PWTimeout:
        pass


async def search_bll(orgao: str = "", numero: str = "", situacao: str = "") -> dict:
    """
    Navigate to BLL Compras public search, fill the form, and return results.

    Args:
        orgao:    Órgão / entity name (partial match accepted by the site)
        numero:   Process number string
        situacao: Situação label as displayed in the dropdown (e.g. "Em Andamento")

    Returns:
        {"results": [...], "count": int}
    """
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=HEADLESS)
        context = await browser.new_context(
            user_agent=USER_AGENT,
            viewport=VIEWPORT,
            locale="pt-BR",
        )
        page = await context.new_page()

        try:
            logger.info("Navigating to %s", BASE_URL)
            await page.goto(BASE_URL, timeout=BROWSER_TIMEOUT_MS, wait_until="domcontentloaded")
            await page.wait_for_load_state("networkidle", timeout=BROWSER_TIMEOUT_MS)

            # Fill form fields (all optional — empty string = don't filter)
            if orgao:
                await _fill_orgao(page, orgao)

            if numero:
                await _fill_numero(page, numero)

            if situacao:
                await _select_situacao(page, situacao)

            # Submit search
            await _click_search(page)

            # Wait for results to load
            await _wait_for_results(page)

            # Extract
            results = await _extract_results(page)
            logger.info("Extracted %d result rows", len(results))
            return {"results": results, "count": len(results)}

        except Exception as exc:
            # Capture a screenshot for debugging when running non-headless
            try:
                screenshot = await page.screenshot(type="png")
                logger.debug("Screenshot captured (%d bytes)", len(screenshot))
            except Exception:
                pass
            raise

        finally:
            await browser.close()


# ---------------------------------------------------------------------------
# Standalone test entry-point
# ---------------------------------------------------------------------------
if __name__ == "__main__":
    import argparse
    import json

    logging.basicConfig(level=logging.DEBUG)

    parser = argparse.ArgumentParser(description="BLL Compras scraper test")
    parser.add_argument("--orgao", default="", help="Órgão filter")
    parser.add_argument("--numero", default="", help="Número do processo")
    parser.add_argument("--situacao", default="", help="Situação")
    args = parser.parse_args()

    result = asyncio.run(search_bll(args.orgao, args.numero, args.situacao))
    print(json.dumps(result, ensure_ascii=False, indent=2))
