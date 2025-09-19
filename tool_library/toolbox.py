

from playwright.async_api import async_playwright, Browser
from playwright.async_api import Page, Browser
from typing import Any, Dict, List, Optional



# Global browser instance
_browser: Browser | None = None
_playwright = None
_page: Page | None = None
# -------------------- Browser Tools --------------------

async def start_browser(executable_path: str = "C:/Program Files/Google/Chrome/Application/chrome.exe") -> str:
    """Start Chromium browser"""
    global _browser, _playwright
    if _playwright is None:
        _playwright = await async_playwright().start()
    _browser = await _playwright.chromium.launch(
        headless=False,
        executable_path=executable_path,
        args=["--disable-blink-features=AutomationControlled"])

    return "Browser started"

async def open_web_page(url: str = "https://www.google.com") -> str:
    """Open a URL in a new tab"""
    global _browser, _page
    if _browser is None:
        return "Browser is not started"
    _page = await _browser.new_page()
    await _page.goto(url, wait_until="networkidle")
    # await page.close()
    return f"Opened {url}"
async def close_web_page(url: str = "https://www.google.com")->str:
    """close a URL in a new tab"""
    global _page
    await _page.close()
    return f"closed {url}"
# async def goto_url(url: str = "https://www.google.com")->str:
#     """use this function for redirection to that url """
  
#     await _page.goto(url, wait_until="networkidle")
#     return f"goto {url}"

async def input_text(query:str,css_selector:str="textarea[name='q']")->str:
    """enter the text in the search box"""
    global _page
    if _page is None:
       return "No page is open"
    await _page.wait_for_selector(css_selector, timeout=50000)
   
    await _page.fill(css_selector, query)
    return f"inputed the {query}"

async def enter_button(css_selector:str="textarea[name='q']")->str:
    """press enter in search box"""
    global _page
    await _page.press(css_selector, "Enter")
    return f"entered  !!"
    # await _page.wait_for_selector("h3")
    # first_result = await _page.inner_text("h3")
    # await _page.close()
    # return f"First Google search result for : {first_result}"


# --- helper: try alternative selectors if the provided selector times out ---
async def _find_alternative_selector(original_selector: str, page, candidates_limit: int = 8) -> Optional[str]:
    """
    Try several plausible alternative selectors (id -> name -> input[name], etc.)
    Returns first found selector string or None.
    """
    # quick parse: if the selector is an id like "#name"
    cand = []
    if original_selector.startswith("#"):
        id_name = original_selector[1:]
        cand += [
            f"input#{id_name}",
            f"textarea#{id_name}",
            f"select#{id_name}",
            f"[name='{id_name}']",
            f"input[name='{id_name}']",
            f"textarea[name='{id_name}']",
            f"select[name='{id_name}']",
            f"#{id_name}"  # retry original
        ]
    elif "name=" in original_selector:
        # input[name='foo'] style
        # extract the name value if possible
        try:
            name_val = original_selector.split("name=")[1].strip("\"' ]")
            cand += [
                f"input[name='{name_val}']",
                f"textarea[name='{name_val}']",
                f"select[name='{name_val}']",
                f"[name='{name_val}']",
                f"#{name_val}"
            ]
        except Exception:
            pass
    else:
        # generic fallback tries
        cand += [original_selector,
                 f"input{original_selector}",
                 f"textarea{original_selector}",
                 f"select{original_selector}"
                ]

    # dedupe while preserving order
    seen = set()
    cand2 = []
    for s in cand:
        if s not in seen:
            seen.add(s)
            cand2.append(s)

    # try each candidate using query_selector (no long waits here)
    for s in cand2[:candidates_limit]:
        el = await page.query_selector(s)
        if el:
            return s
    return None
# --- main field filler (single-field) ---
async def fill_form_field(selector: str, value: Any, wait_timeout: int = 5000) -> Dict[str, Any]:
    """
    Async function that fills ONE field (Playwright async).
    Returns a dict: {"ok": bool, "selector": used_selector, "original_selector": original, "message": str}
    """
    global _page
    if _page is None:
        return {"ok": False, "selector": selector, "original_selector": selector, "message": "No page open"}

    original_selector = selector

    # # Wait for selector initially (short timeout)
    # try:
    #     await _page.wait_for_selector(selector, timeout=wait_timeout)
    # except Exception:
    #     # try alternative selectors heuristically
    #     alt = await _find_alternative_selector(selector, _page)
    #     if alt:
    #         selector = alt
    #     else:
    #         return {"ok": False, "selector": selector, "original_selector": original_selector,
    #                 "message": f"Selector not found (timeout): {original_selector}"}

    # get element handle
    element = await _page.query_selector(selector)
    if not element:
        return {"ok": False, "selector": selector, "original_selector": original_selector,
                "message": f"Selector not found: {selector}"}

    # detect tag/type
    try:
        tag = (await element.evaluate("el => el.tagName.toLowerCase()")) or ""
    except Exception as e:
        return {"ok": False, "selector": selector, "original_selector": original_selector,
                "message": f"evaluate() failed: {e}"}

    input_type = await element.evaluate("el => el.type ? el.type.toLowerCase() : null")

    # handle standard text fields
    if tag in ["input", "textarea"] and input_type not in ["checkbox", "radio", "file", "button", "submit"]:
        try:
            await element.fill(str(value))
            return {"ok": True, "selector": selector, "original_selector": original_selector,
                    "message": f"Filled {selector} with '{value}'"}
        except Exception as e:
            return {"ok": False, "selector": selector, "original_selector": original_selector,
                    "message": f"fill() failed: {e}"}

    # file upload
    if tag == "input" and input_type == "file":
        try:
            # value may be a str path or list of paths
            await element.set_input_files(value)
            return {"ok": True, "selector": selector, "original_selector": original_selector,
                    "message": f"Uploaded file(s) {value} into {selector}"}
        except Exception as e:
            return {"ok": False, "selector": selector, "original_selector": original_selector,
                    "message": f"set_input_files() failed: {e}"}

    # select box
    if tag == "select":
        try:
            # select_option accepts a value or list; here we pass string
            await element.select_option(str(value))
            return {"ok": True, "selector": selector, "original_selector": original_selector,
                    "message": f"Selected '{value}' in {selector}"}
        except Exception as e:
            return {"ok": False, "selector": selector, "original_selector": original_selector,
                    "message": f"select_option() failed: {e}"}

    # checkbox
    if tag == "input" and input_type == "checkbox":
        try:
            want_checked = str(value).lower() in ["true", "1", "yes", "on"]
            is_checked = await element.is_checked()
            if want_checked and not is_checked:
                await element.check()
                return {"ok": True, "selector": selector, "original_selector": original_selector,
                        "message": f"Checked {selector}"}
            elif not want_checked and is_checked:
                await element.uncheck()
                return {"ok": True, "selector": selector, "original_selector": original_selector,
                        "message": f"Unchecked {selector}"}
            else:
                return {"ok": True, "selector": selector, "original_selector": original_selector,
                        "message": f"No change (already {'checked' if is_checked else 'unchecked'})"}
        except Exception as e:
            return {"ok": False, "selector": selector, "original_selector": original_selector,
                    "message": f"checkbox action failed: {e}"}

    # radio (we assume selector points to a specific radio input)
    if tag == "input" and input_type == "radio":
        try:
            await element.check()
            return {"ok": True, "selector": selector, "original_selector": original_selector,
                    "message": f"Selected radio {selector}"}
        except Exception as e:
            return {"ok": False, "selector": selector, "original_selector": original_selector,
                    "message": f"radio action failed: {e}"}

    # fallback: unsupported element
    return {"ok": False, "selector": selector, "original_selector": original_selector,
            "message": f"Unsupported element type: <{tag} type='{input_type}'>"}



            
   
# --- evaluation helper: check required fields (example) ---
async def evaluate_field_of_form(form_selector: str) -> Dict[str, Any]:
    """
    Check required fields inside form_selector and return status.
    """
    global _page
    if _page is None:
        return {"ok": False, "message": "No page open"}

    sel = f"{form_selector} [required]"
    elems = await _page.query_selector_all(sel)
    missing = []
    for el in elems:
        tag = (await el.evaluate("el => el.tagName.toLowerCase()")) or ""
        itype = await el.evaluate("el => el.type ? el.type.toLowerCase() : null")
        try:
            if tag == "input" and itype == "checkbox":
                if not await el.is_checked():
                    missing.append(await el.get_attribute("name") or await el.get_attribute("id") or "unknown")
            else:
                val = await el.input_value()
                if not (val and val.strip()):
                    missing.append(await el.get_attribute("name") or await el.get_attribute("id") or "unknown")
        except Exception:
            missing.append(await el.get_attribute("name") or await el.get_attribute("id") or "unknown")

    ok = len(missing) == 0
    return {"ok": ok, "missing_required": missing}

# async def search_google(query: str) -> str:
#     """Search Google and return first result"""
#     global _browser
#     if _browser is None:
#         return "Browser is not started"
#     page = await _browser.new_page()
#     await page.goto("https://www.google.com", wait_until="networkidle")
#     await page.fill("textarea[name='q']", query)
#     await page.press("textarea[name='q']", "Enter")
#     await page.wait_for_selector("h3")
#     first_result = await page.inner_text("h3")
#     await page.close()
#     return f"First Google search result for '{query}': {first_result}"
async def close_browser() -> str:
    global _browser, _page
    if _browser:
        await _browser.close()
        _browser = None
        _page = None
        return "Browser closed"
    return "Browser was not running"


async def stop_playwright() -> str:
    """Stop Playwright"""
    global _playwright
    if _playwright:
        await _playwright.stop()
        _playwright = None
        return "Playwright stopped"
    return "Playwright was not running"

async def find_dom()->str:
    "find the dom of a web page"
    global _page
    if _page is None:
       return "No page is open"
    dom =await _page.content()
    return dom