import json, sys
from urllib.error import HTTPError
from urllib.request import urlopen
base = sys.argv[1].rstrip("/") if len(sys.argv) == 2 else "http://127.0.0.1:8418"
if base not in ("http://127.0.0.1:8411", "http://127.0.0.1:8418"):
    raise SystemExit("Use one of the two local demo listeners")
for book, code, left in [("1", 200, 2), ("2", 200, 0), ("9", 404, None)]:
    try:
        response = urlopen(base + "/stock/" + book, timeout=4)
    except HTTPError as error:
        response = error
    with response:
        data = json.load(response)
        assert response.status == code, (book, response.status)
        if code == 200:
            assert data["id"] == book and data["left"] == left
            assert data["source"] == "A"
        else:
            assert data["error"] == "missing"
        print(book, response.status, data)
