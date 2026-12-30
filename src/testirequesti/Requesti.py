import requests
import re
from functools import wraps
from unittest.mock import patch
import logging
import json
from . import Responsi


class Requesti():
    def __init__(self, capture_file, exact_urls=True):
        """ New Requesti instance using a packet capture file

        Arguments:
            capture_file: A path to a .har file
            exact_urls:
                @TODO
                If False, preform some preprocesing of URLs to match against
                remove http[s]://www and trailing /, lowercase.
        """
        self.exact_urls = exact_urls
        if capture_file.endswith(".har"):
            with open(capture_file, "r") as fp:
                self.capture = json.load(fp)['log']['entries']
        elif capture_file.endswith(".cap"):
            raise NotImplementedError(".cap files not implemented yet")
        else:
            raise ValueError("Unknown filetype {}".format(capture_file))

    def find_packets(self, url_regex, params=None):
        """ Searches capture for a packet matching url, and optionally params

        Arguments:
            url_regex: match only packets with url matching this regex statement
            params:
                @TODO
                an optional dictionary of additional http request header filters
        Returns:
            A list of matching request/response pairs from capture file
        """
        if params:
            raise NotImplementedError("Parameter limiting is not Implmented")
        matched = [
            e for e in self.capture
            if re.match(url_regex, e['request']['url'])
        ]
        return matched

    def mock_request(self, method, url, params=None, **kwargs):
        """Replay the first HAR entry matching the HTTP method and URL."""
        if not self.exact_urls or params:
            raise NotImplementedError(
                "Matching against parameters and non-exact urls not yet implemented"
            )
        method = method.upper()
        matches = [
            entry for entry in self.capture
            if entry["request"]["url"] == url
            and entry["request"].get("method", "GET").upper() == method
        ]
        if not matches:
            raise Warning("No packets matched {} {}".format(method, url))
        if len(matches) > 1:
            logging.debug("Multiple entries for %s %s, using the first", method, url)
        return Responsi(matches[0])

    def mock_get(self, url, params=None, **kwargs):
        return self.mock_request("GET", url, params=params, **kwargs)

    def inject_get_request(self, func):
        """Keep the original GET-only decorator available."""
        return patch.object(requests, "get", self.mock_get)(func)

    def inject_requests(self, func):
        """Patch the common dispatcher and its public alias for one call."""
        @wraps(func)
        def wrapper(*args, **kwargs):
            with patch.object(requests.api, "request", self.mock_request), \
                    patch.object(requests, "request", self.mock_request):
                return func(*args, **kwargs)
        return wrapper


def patch_requests(func, capture_file):
    return Requesti(capture_file).inject_requests(func)
