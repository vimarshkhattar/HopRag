"""HopRAG -- GraphRAG for multi-hop question answering.

Side effect on import: point OpenSSL at certifi's CA bundle.

The python.org framework build of Python 3.14 ships with no system CA store
(`ssl.get_default_verify_paths().cafile` is None), so every stdlib HTTPS call
fails with CERTIFICATE_VERIFY_FAILED. requests/huggingface_hub carry their own
bundle and are unaffected, which makes this a trap: most things work, and the
one that does not fails far from the cause.
"""

import os as _os

try:
    import certifi as _certifi

    _os.environ.setdefault("SSL_CERT_FILE", _certifi.where())
    _os.environ.setdefault("REQUESTS_CA_BUNDLE", _certifi.where())
except ImportError:  # pragma: no cover
    pass
