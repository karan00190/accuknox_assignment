import json
from urllib.parse import urlencode
from urllib.request import Request, urlopen


def get_json(url, params):
    request = Request(
        f"{url}?{urlencode(params)}",
        headers={"Accept": "application/json", "User-Agent": "DataAssignment/1.0"},
    )
    with urlopen(request, timeout=20) as response:
        return json.load(response)