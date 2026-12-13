def lookup(fetch, now, budget_ms):
    for replica in ("A", "B"):
        try:
            status, qty = fetch(replica, budget_ms)
        except TimeoutError:
            continue
        if status == 200 and qty:
            return status, qty
    return 200, 0
