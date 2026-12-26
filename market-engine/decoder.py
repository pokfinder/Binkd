"""Conservative transaction price decoder for validation, not settlement."""
from decimal import Decimal, InvalidOperation

def execution_price(tx, base_vault, quote_vault, base_mint, quote_mint):
    if base_vault == quote_vault or base_mint == quote_mint:
        return None
    try:
        meta = tx["meta"]
        if meta["err"] is not None:
            return None
        keys = tx["transaction"]["message"]["accountKeys"]
        keys = [k["pubkey"] if isinstance(k, dict) else k for k in keys]
        loaded = meta.get("loadedAddresses") or {}
        keys += loaded.get("writable", []) + loaded.get("readonly", [])
        def delta(vault, mint):
            idx = keys.index(vault)
            def amount(side):
                rows = [r for r in meta[side] if r["accountIndex"] == idx and r["mint"] == mint]
                if len(rows) != 1:
                    raise ValueError("ambiguous vault")
                a = rows[0]["uiTokenAmount"]
                return Decimal(a["amount"]).scaleb(-int(a["decimals"]))
            return amount("postTokenBalances") - amount("preTokenBalances")
        b, q = delta(base_vault, base_mint), delta(quote_vault, quote_mint)
        if not b.is_finite() or not q.is_finite() or b*q >= 0:
            return None
        return abs(q/b)
    except (KeyError, ValueError, TypeError, IndexError, InvalidOperation, ZeroDivisionError):
        return None
