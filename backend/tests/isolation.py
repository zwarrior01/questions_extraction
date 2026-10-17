"""Tests never reach production.

Installed by conftest.py before any test module is imported:
  * the Supabase settings are replaced by an unreachable loopback address, so a .env with
    real credentials is never used (load_dotenv does not override variables already set);
  * every network connection to a host other than loopback is refused.

Tests that need a real database run only against a project named explicitly, which must
not be production:
    SADHANA_TEST_SUPABASE_URL=https://STAGING_REF.supabase.co
    SADHANA_TEST_SUPABASE_ANON_KEY=...            (and/or)
    SADHANA_TEST_SUPABASE_SERVICE_ROLE_KEY=...
Only that host is then reachable.
"""
import os
import socket
from urllib.parse import urlparse

PRODUCTION_SUPABASE_REFS = {"xuzzwexknlfkifsjkyyy"}
OFFLINE_URL = "http://127.0.0.1:9"
_installed = False


def staging_host():
    """The one remote host tests may reach, or None. Refuses production."""
    url = os.environ.get("SADHANA_TEST_SUPABASE_URL", "").strip()
    if not url:
        return None
    host = (urlparse(url).hostname or "").lower()
    if not host or any(host.startswith(ref + ".") for ref in PRODUCTION_SUPABASE_REFS):
        raise RuntimeError("SADHANA_TEST_SUPABASE_URL points at production; tests refuse to run")
    return host


def _allowed(host, allowed):
    host = (host.decode() if isinstance(host, bytes) else str(host or "")).lower()
    return host in ("localhost", "::1", "") or host.startswith("127.") or host == allowed


def install():
    global _installed
    if _installed:
        return
    allowed = staging_host()
    if allowed:
        url = os.environ["SADHANA_TEST_SUPABASE_URL"].strip()
        anon = os.environ.get("SADHANA_TEST_SUPABASE_ANON_KEY", "")
        service = os.environ.get("SADHANA_TEST_SUPABASE_SERVICE_ROLE_KEY", "")
        settings = {"SUPABASE_URL": url, "SUPABASE_ANON_KEY": anon, "SUPABASE_KEY": anon or service,
                    "SUPABASE_SERVICE_ROLE_KEY": service}
    else:
        settings = {"SUPABASE_URL": OFFLINE_URL, "SUPABASE_ANON_KEY": "offline-test-key",
                    "SUPABASE_KEY": "offline-test-key", "SUPABASE_SERVICE_ROLE_KEY": "offline-test-key"}
    os.environ.update(settings)

    real_getaddrinfo = socket.getaddrinfo

    def guarded_getaddrinfo(host, *args, **kwargs):
        if not _allowed(host, allowed):
            raise OSError(f"blocked by test isolation: {host} (see backend/tests/isolation.py)")
        return real_getaddrinfo(host, *args, **kwargs)

    socket.getaddrinfo = guarded_getaddrinfo
    _installed = True
