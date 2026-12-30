# Testi Requesti - Mocking utils for pytest.
Mock HTTP Responses by replying Responses from a capture file.
Use `@patch_requests` to replay top-level `requests` calls from a HAR file.
It supports GET, POST, PUT, PATCH, DELETE, HEAD and OPTIONS, as well as
`requests.request(method, url)`. The first matching HTTP method and exact URL
wins. Request bodies and headers are not used for matching. Include any query
string in the captured URL. Separate `params` matching is not supported.

Calls through a separately created `requests.Session` are outside the decorator.

## To generate a HAR file

### Firefox
To generate a .har file in Firefox, open the network console (Ctrl + Shift + E) and start browsing.
When done, right click on ths capture window and "Save All As HAR".


## Examples

inject mocked requests onto requests.get 
```python
from testirequesti import Requesti, patch_requests

URL = "https://some-url.com/"

@patch_requests("project_root/tests/data/session.har")
def test_something():
    mocked_response = requests.get(URL)
```

To find all captured packets to url
```python
requesti = Requesti(HAR_FILE)
url_regex = "^http.*.parliament\.uk"
matched = requesti.find_packets(url_regex)
```
