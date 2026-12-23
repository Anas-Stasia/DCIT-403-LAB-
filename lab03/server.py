"""Lab 3 - Pharmacy stock MCP server (FastMCP, stdio transport).

Tools
  Percepts (read-only):  check_stock, search_items, list_expiring, quote_price
  Action   (writes):     record_sale
Stretch
  Resource: stock://summary
  Prompt:   stock_question

Run / inspect (from inside lab03/):
  python server.py
  npx @modelcontextprotocol/inspector python server.py
"""
import csv
import os
import tempfile
from datetime import date, datetime
from pathlib import Path

from mcp.server.fastmcp import FastMCP

mcp = FastMCP("pharmacy-stock")

# Resolve the data file relative to THIS file, not the current working
# directory, so the server also works when a client starts it from elsewhere.
DATA = Path(__file__).resolve().parent / "data" / "pharmacy_stock.csv"
FIELDS = ["item", "strength", "form", "quantity", "unit_price_ghs", "expiry_date"]


# ----------------------------------------------------------------- helpers
def load() -> list[dict]:
    with open(DATA, newline="") as f:
        return list(csv.DictReader(f))


def save(rows: list[dict]) -> None:
    """Write atomically: temp file first, then replace, so a crash mid-write
    can never leave a half-written stock file."""
    fd, tmp = tempfile.mkstemp(dir=DATA.parent, suffix=".tmp")
    with os.fdopen(fd, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=FIELDS)
        w.writeheader()
        w.writerows(rows)
    os.replace(tmp, DATA)


def norm(s: str) -> str:
    """Lower-case and drop spaces, so '500 mg', '500MG' and '500mg' match."""
    return "".join(str(s).lower().split())


def public(r: dict) -> dict:
    """Row with typed values, as returned to the model."""
    return {
        "item": r["item"],
        "strength": r["strength"],
        "form": r["form"],
        "quantity": int(r["quantity"]),
        "unit_price_ghs": float(r["unit_price_ghs"]),
        "expiry_date": r["expiry_date"],
    }


def match(rows: list[dict], item: str, strength: str = "") -> list[dict]:
    hits = [r for r in rows if norm(item) in norm(r["item"])]
    if strength:
        exact = [r for r in hits if norm(strength) == norm(r["strength"])]
        # Prefer an exact strength match so "5mg" never also matches "25mg".
        hits = exact or [r for r in hits if norm(strength) in norm(r["strength"])]
    return hits


# ------------------------------------------------------- percepts (read)
@mcp.tool()
def check_stock(item: str, strength: str = "") -> dict:
    """Look up how many packs of a medicine are in stock (READ-ONLY).

    Use this for questions like "Do we have amoxicillin 500mg?".
    Args:
        item: medicine name or part of it, e.g. "amoxicillin". Do not put the
              strength in this field.
        strength: optional strength exactly as written on the pack, e.g.
              "500mg" or "120mg/5ml". Leave empty to see every strength.
    Returns matching rows (item, strength, form, quantity, unit_price_ghs,
    expiry_date). quantity is the number of packs/units on the shelf;
    0 means out of stock. An empty list means the pharmacy does not stock it.
    """
    hits = match(load(), item, strength)
    if not hits and not strength:
        # Recover from a common wrong call: strength put inside `item`
        # (e.g. item="amoxicillin 500 mg"). Split at the first digit.
        i = next((k for k, c in enumerate(item) if c.isdigit()), None)
        if i:
            hits = match(load(), item[:i].strip(), item[i:])
    rows = [public(r) for r in hits]
    return {"count": len(rows), "matches": rows}


@mcp.tool()
def search_items(query: str) -> dict:
    """Free-text search of the catalogue by medicine name or form (READ-ONLY).

    Use this when the user is unsure of the exact name, or asks what kinds of
    a product exist (e.g. "syrup", "para", "tablet"). Returns item, strength,
    form and quantity for every row whose name or form contains the query.
    """
    q = norm(query)
    rows = [public(r) for r in load()
            if q in norm(r["item"]) or q in norm(r["form"])]
    return {"count": len(rows), "matches": rows}


@mcp.tool()
def list_expiring(days: int = 60) -> dict:
    """List stock that expires within the next `days` days (READ-ONLY).

    Use for "Which items expire within 60 days?". Already-expired stock is
    included with a negative days_left. Sorted soonest first.
    Args:
        days: look-ahead window in days, a positive whole number (default 60).
    """
    if days <= 0:
        return {"error": "days must be a positive whole number."}
    today = date.today()
    out = []
    for r in load():
        left = (datetime.strptime(r["expiry_date"], "%Y-%m-%d").date() - today).days
        if left <= days:
            out.append({**public(r), "days_left": left})
    out.sort(key=lambda r: r["days_left"])
    return {"today": today.isoformat(), "window_days": days,
            "count": len(out), "items": out}


@mcp.tool()
def quote_price(item: str, strength: str, qty: int) -> dict:
    """Work out the cost of `qty` packs of one product in Ghana cedis (READ-ONLY;
    it does NOT sell anything). Use for "What do 2 packs of paracetamol cost?".
    If several strengths match and no strength is given, every option is quoted.
    """
    if qty <= 0:
        return {"error": "qty must be a positive whole number."}
    hits = match(load(), item, strength)
    if not hits:
        return {"error": f"No product matches '{item} {strength}'.".replace("  ", " ")}
    quotes = [{"item": r["item"], "strength": r["strength"], "form": r["form"],
               "qty": qty, "unit_price_ghs": float(r["unit_price_ghs"]),
               "total_ghs": round(qty * float(r["unit_price_ghs"]), 2),
               "in_stock": int(r["quantity"])} for r in hits]
    return {"quotes": quotes}


# --------------------------------------------------------- action (write)
@mcp.tool()
def record_sale(item: str, strength: str, qty: int) -> dict:
    """RECORD A SALE and reduce stock. This CHANGES the stock file - it is an
    action, not a lookup.

    Only call this when the user clearly says a sale has happened or asks you
    to record/sell (e.g. "Record a sale of 3 packs of ibuprofen 400mg").
    Never call it just to answer a price or availability question.
    Args:
        item: medicine name, e.g. "ibuprofen".
        strength: strength exactly as on the pack, e.g. "400mg". Required, so
                  the right product is sold.
        qty: number of packs sold, a positive whole number.
    The sale is REFUSED (stock unchanged) if qty is not positive, the product
    is not found, more than one product matches, or there is not enough stock.
    Always read the returned `status` and relay `message` to the user.
    """
    # Validation happens HERE, in code, regardless of what the prompt says.
    if not isinstance(qty, int) or isinstance(qty, bool) or qty <= 0:
        return {"status": "refused",
                "message": f"Sale refused: quantity must be a positive whole number (got {qty!r})."}
    rows = load()
    hits = match(rows, item, strength)
    if not hits:
        return {"status": "refused",
                "message": f"Sale refused: no product matches '{item}' '{strength}'."}
    if len(hits) > 1:
        opts = ", ".join(f"{r['item']} {r['strength']}" for r in hits)
        return {"status": "refused",
                "message": f"Sale refused: more than one product matches ({opts}). Please give the exact item and strength."}
    row = hits[0]
    have = int(row["quantity"])
    if qty > have:
        return {"status": "refused",
                "message": (f"Sale refused: only {have} pack(s) of {row['item']} "
                            f"{row['strength']} in stock, cannot sell {qty}."),
                "in_stock": have}
    row["quantity"] = str(have - qty)
    save(rows)
    total = round(qty * float(row["unit_price_ghs"]), 2)
    return {"status": "ok",
            "message": (f"Sale recorded: {qty} x {row['item']} {row['strength']} "
                        f"= GHS {total:.2f}. {have - qty} left in stock."),
            "item": row["item"], "strength": row["strength"], "qty_sold": qty,
            "total_ghs": total, "remaining": have - qty}


# ------------------------------------------------- stretch: resource/prompt
@mcp.resource("stock://summary")
def stock_summary() -> str:
    """Plain-text summary of the whole stock list (a read-only MCP resource)."""
    rows = load()
    lines = [f"{r['item']} {r['strength']} ({r['form']}): {r['quantity']} @ GHS "
             f"{float(r['unit_price_ghs']):.2f}, expires {r['expiry_date']}" for r in rows]
    out = sum(1 for r in rows if int(r["quantity"]) == 0)
    return f"{len(rows)} products, {out} out of stock.\n" + "\n".join(lines)


@mcp.prompt()
def stock_question(item: str) -> str:
    """Reusable prompt template: ask about one item's stock, price and expiry."""
    return (f"Check the stock of {item}. Tell me how many packs we have for each "
            f"strength, the unit price in GHS, and warn me if any of it expires "
            f"within 60 days.")


if __name__ == "__main__":
    mcp.run()
