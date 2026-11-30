# Implementation Plan — Libaasekhas Playwright Test Framework

## Context

The project is a small Page Object Model (POM) UI test suite for https://libasekhasbynaheed.com/ that uses **pytest 9.2.0 + Playwright 1.64.1 + pytest-playwright 0.10.0** (Python 3.14, local `venv`). It has one page object and one test so far. This plan lists what the analysis found and how to make the suite reliable and easy to extend before more pages and tests are added.

### Current files
| File | Role |
|---|---|
| `Pages/home_page.py` | `HomePage` page object: `open()`, `get_title()`, `click_products()` |
| `Test/test_home.py` | `test_click_product`: opens home, clicks the "chrizma Emroiderd 3pc" product, checks the URL and heading |
| `conftest.py` | Custom session `browser` fixture (Chromium, `headless=False`) and function `page` fixture |
| `pytest.ini` | `testpaths = Test`; addopts commented out |

### Findings

**Pages/home_page.py**
1. `wait_until="commit"` returns before the DOM loads, so `get_title()` can return an empty string and clicks can race the page render.
2. `product = ...click()` assigns to an unused variable (`click()` returns `None`), and the call has broken indentation.
3. The base URL and product name are hard-coded inside the methods.
4. `click_products()` (plural) clicks one hard-coded product. It should take the product name as a parameter.
5. `get_by_role("link", name=...)` does substring matching. Product cards usually contain two links (image and title), which risks a strict-mode violation.
6. `self.response` is only created inside `open()` and is never used.

**Test/test_home.py**
7. The title is printed, not asserted.
8. The full product URL is hard-coded. It should come from a base URL plus a path.
9. It imports `re` only for the heading regex. That is fine, but the product name is duplicated between the test and the page object.

**conftest.py / config**
10. `conftest.py` overrides pytest-playwright's built-in `browser`/`page` fixtures. This silently disables the plugin's CLI options (`--headed`, `--browser`, `--tracing`, `--screenshot`, `--video`, `--base-url`), so the commented-out addopts in `pytest.ini` would do nothing.
11. `headless=False` is hard-coded, which breaks CI and headless runs.
12. There are no `__init__.py` files and no `pythonpath` setting. `from Pages.home_page import HomePage` only works because pytest happens to put the rootdir on `sys.path`.
13. `__pycache__/*.pyc` files are staged in git, including the stale `Pages/__pycache__/test_home...pyc` and `__pycache__/Home...pyc`. There is no `.gitignore` and no `requirements.txt`.

## Implementation Steps

### Step 1: Repo hygiene
- Add `.gitignore` with `__pycache__/`, `*.pyc`, `.pytest_cache/`, `venv/`, `test-results/`, `report.html`.
- Unstage the cached bytecode: `git rm -r --cached Pages/__pycache__ Test/__pycache__ __pycache__`.
- Add `requirements.txt` that pins `pytest==9.2.0`, `playwright==1.64.1`, `pytest-playwright==0.10.0`, plus `pytest-html` if HTML reports are enabled.
- Add empty `Pages/__init__.py` and `Test/__init__.py`.

### Step 2: Configure pytest (`pytest.ini`)
```ini
[pytest]
testpaths = Test
pythonpath = .
base_url = https://libasekhasbynaheed.com
addopts = -v --browser chromium --tracing retain-on-failure --screenshot only-on-failure
markers =
    smoke: quick critical-path checks
```
(`base_url` is supported through `pytest-base-url`, which pytest-playwright installs as a dependency.)

### Step 3: Simplify `conftest.py`
- Remove the custom `browser` and `page` fixtures and use pytest-playwright's fixtures, which already handle the browser and context lifecycle.
- Keep only a `browser_context_args` override if needed, for example viewport, locale, or `ignore_https_errors`.
- To watch a run in a visible browser, use `pytest --headed` (and `--slowmo 500` to slow it down).

### Step 4: Refactor `Pages/` into a POM structure
- **New `Pages/base_page.py`**: a `BasePage` class with `page`, `navigate(path="/")` (uses `page.goto(path, wait_until="domcontentloaded")`, which resolves against `base_url`), and `title()`.
- **`Pages/home_page.py`**: `HomePage(BasePage)`
  - `open()` → `self.navigate("/")`, returns `self`.
  - `open_product(name: str)` → `self.page.get_by_role("link", name=name, exact=True).first.click()`, returns a `ProductPage`.
  - Remove the unused `response`/`product` variables and fix the indentation.
- **New `Pages/product_page.py`**: `ProductPage(BasePage)` with a `heading(name)` locator and room for later actions such as `add_to_cart()`.

### Step 5: Rewrite `Test/test_home.py`
```python
import re
from playwright.sync_api import expect
from Pages.home_page import HomePage

PRODUCT = "chrizma Emroiderd 3pc"   # spelling matches the live site

def test_home_page_loads(page):
    HomePage(page).open()
    expect(page).to_have_title(re.compile(r"Libas", re.I))

def test_open_product(page):
    product = HomePage(page).open().open_product(PRODUCT)
    expect(page).to_have_url(re.compile(r"/product/chrizma-emroiderd-3pc/?$"))
    expect(product.heading(PRODUCT)).to_be_visible()
```
- Replace `print` with real assertions.
- Use web-first `expect` assertions, which retry automatically, instead of manual waits.

### Step 6 (optional, later)
- Move test data such as product names into a `data/` module or fixture.
- Add more page objects (cart, checkout, search) following the `BasePage` pattern.
- Add a GitHub Actions workflow: `pip install -r requirements.txt && playwright install --with-deps chromium && pytest`.

## Critical files
- Modify: `conftest.py`, `pytest.ini`, `Pages/home_page.py`, `Test/test_home.py`
- Create: `.gitignore`, `requirements.txt`, `Pages/__init__.py`, `Test/__init__.py`, `Pages/base_page.py`, `Pages/product_page.py`

## Verification
1. `venv\Scripts\activate` then `pip install -r requirements.txt`.
2. Run `pytest`: both tests should pass headless as `[chromium]`.
3. Run `pytest --headed --slowmo 500` to watch the flow visually.
4. Force a failure, for example a wrong product name, and confirm a trace and screenshot appear in `test-results/`. Open the trace with `playwright show-trace`.
5. Run `git status` and confirm no `.pyc` files are tracked.

## Implementation notes (what changed from the plan)
- **Navigation uses `wait_until="commit"`, not `"domcontentloaded"`.** The site streams its HTML very slowly: products render after about 40s, and DOMContentLoaded fires after about 75–100s. Finding #1 was wrong; waiting for `commit` is correct here, and locators/`expect()` do the waiting.
- **`conftest.py` sets a regular desktop Chrome user agent.** With Chromium's default headless user agent, the product list never loaded.
- **`conftest.py` raises timeouts to 120s** (actions, navigation and `expect`) through an autouse fixture.
- **`pytest-base-url` is not needed.** pytest-playwright 0.10 reads the `base_url` ini setting itself.
- The remaining `PytestRemovedIn10Warning` comes from pytest-playwright's internal `base_url` fallback, not from project code.
