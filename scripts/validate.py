"""Checks catalog.json against the rules FlankSpeed Connect applies (codeunit "FSCX Online Catalog").
A file that fails here would be rejected by every installation, which then falls back to flankspeed.se
and the built-in list. Usage: python scripts/validate.py [catalog.json]"""
import json
import re
import sys
import uuid

CATEGORIES = {"settlement", "documents", "integrations", "billing", "tools"}
MAX_SIZE = 512000
VERSION = re.compile(r"^\d+(\.\d+){1,3}$")


def fail(message):
    print("ERROR: " + message)
    sys.exit(1)


def is_web_url(url):
    return url.lower().startswith(("https://", "http://"))


def main(path):
    with open(path, encoding="utf-8") as f:
        body = f.read()
    if len(body) > MAX_SIZE:
        fail(f"file is larger than {MAX_SIZE} characters")
    try:
        catalog = json.loads(body)
    except ValueError as e:
        fail(f"invalid JSON: {e}")
    if catalog.get("schemaVersion") != 1:
        fail("schemaVersion must be 1")
    products = catalog.get("products")
    if not isinstance(products, list):
        fail("products must be an array")
    if not products:
        fail("products is empty: installations would delete their whole catalog")
    seen = set()
    parents = {}
    for position, product in enumerate(products, 1):
        if not isinstance(product, dict):
            fail(f"product {position} is not an object")
        try:
            app_id = uuid.UUID(str(product.get("appId", "")))
        except ValueError:
            fail(f"product {position} has no valid appId")
        if app_id.int == 0:
            fail(f"product {position} has an empty appId")
        if app_id in seen:
            fail(f"app ID {app_id} is listed twice")
        seen.add(app_id)
        name = product.get("name", "")
        if not name:
            fail(f"product {position} has no name")
        for key, limit in (("name", 100), ("description", 250), ("icon", 10), ("webUrl", 250), ("marketplaceUrl", 250)):
            if len(str(product.get(key) or "")) > limit:
                fail(f"{name}: {key} is longer than {limit} characters (it would be cut off)")
        for key in ("webUrl", "marketplaceUrl"):
            url = product.get(key) or ""
            if url and not is_web_url(url):
                fail(f"{name}: {key} is not an http or https link")
        latest = str(product.get("latestVersion") or "")
        if latest and not VERSION.match(latest):
            fail(f"{name}: latestVersion '{latest}' is not a version like 1.5.0.321")
        parent = str(product.get("parentAppId") or "")
        if parent:
            try:
                parents[app_id] = (name, uuid.UUID(parent))
            except ValueError:
                fail(f"{name}: parentAppId '{parent}' is not a valid app ID")
        category = str(product.get("category", "")).lower()
        if category not in CATEGORIES:
            print(f"WARNING: {name}: unknown category '{product.get('category')}' is shown under Tools")
    for app_id, (name, parent) in parents.items():
        if parent == app_id or parent not in seen or parent in parents:
            fail(f"{name}: parentAppId {parent} is not a main product in this file")
    print(f"OK: {len(products)} products, version {catalog.get('version', '')}")


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "catalog.json")
