from .Responsi import Responsi
from .Requesti import Requesti


def patch_requests(capture_file):
    """Replay top-level requests calls from a HAR file during a test."""
    return Requesti(capture_file).inject_requests
