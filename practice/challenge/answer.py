def lookup(fetch, now, budget_ms):
    deadline = now() + budget_ms
    for replica in ("A", "B"):
        remaining = deadline - now()
        if remaining <= 0:
            break
        try:
            status, qty = fetch(replica, remaining)
        except TimeoutError:
            continue
        if status != 503:
            return status, qty
    return 503, None
