"""The test suite cannot reach production (see isolation.py)."""
import os
import socket

import pytest


def test_production_and_remote_hosts_are_unreachable():
    for host in ("xuzzwexknlfkifsjkyyy.supabase.co", "api.deepseek.com", "example.com"):
        with pytest.raises(OSError, match="blocked by test isolation"):
            socket.getaddrinfo(host, 443)


def test_pipeline_client_is_never_production():
    from backend.services.supabase_service import get_supabase_client
    assert "xuzzwexknlfkifsjkyyy" not in os.environ["SUPABASE_URL"]
    if not os.environ.get("SADHANA_TEST_SUPABASE_URL"):
        assert os.environ["SUPABASE_URL"].startswith("http://127.0.0.1")
    client = get_supabase_client(fresh=True)
    with pytest.raises(Exception):
        client.table("questions").select("id").limit(1).execute()
