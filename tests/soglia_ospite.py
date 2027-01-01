"""Client di test come ospite con invito sintetico (solo percorso deterministico, senza AI).

Usato dalle suite di lettura del Canone Alpha: il gate Soglia richiede proprietario
o invito valido; qui l'invito è inventato e l'hash è sostituito solo durante la chiamata.
"""
import hashlib
from unittest.mock import patch

import api.tarot_alpha as alpha

INVITO_TEST = "synthetic-soglia-test-invitation"
_HASH = hashlib.sha256(INVITO_TEST.encode()).hexdigest()


class Ospite:
    def __init__(self, client):
        self._client = client

    def _run(self, metodo, *args, **kwargs):
        with patch.object(alpha, "GUEST_INVITE_HASHES", frozenset({_HASH})):
            return metodo(*args, **kwargs)

    def get(self, url, query_string=None, **kwargs):
        query = dict(query_string or {})
        query.setdefault("invito", INVITO_TEST)
        return self._run(self._client.get, url, query_string=query, **kwargs)

    def post(self, url, json=None, **kwargs):
        body = dict(json or {})
        body.setdefault("invito", INVITO_TEST)
        return self._run(self._client.post, url, json=body, **kwargs)


def ospite(client):
    return Ospite(client)
