import zoho_auth
import time
from unittest.mock import Mock


def test_no_cached_token(monkeypatch):
    monkeypatch.setattr(zoho_auth, "cached_access_token", None)
    monkeypatch.setattr(zoho_auth, "expires_at", 0)

    mock_refresh = Mock(return_value={
        "access_token": "test_token",
        "expires_in": 3600
    })

    monkeypatch.setattr(
        zoho_auth, "refresh_access_token", mock_refresh
    )

    token = zoho_auth.get_access_token()

    assert token == "test_token"
    mock_refresh.assert_called_once()

def test_valid_cached_token(monkeypatch):
    monkeypatch.setattr(zoho_auth, "cached_access_token", "cached_token")
    monkeypatch.setattr(zoho_auth, "expires_at", int(time.time()) + 3600)

    mock_refresh = Mock(return_value={
        "access_token": "test_token",
        "expires_in": 3600
    })

    monkeypatch.setattr(
        zoho_auth, "refresh_access_token", mock_refresh
    )

    token = zoho_auth.get_access_token()

    assert token == "cached_token"
    mock_refresh.assert_not_called()

def test_expired_token(monkeypatch):
    monkeypatch.setattr(zoho_auth, "cached_access_token", "cached_token")
    monkeypatch.setattr(zoho_auth, "expires_at", 0)

    mock_refresh = Mock(return_value={
        "access_token": "test_token",
        "expires_in": 3600
    })

    monkeypatch.setattr(
        zoho_auth, "refresh_access_token", mock_refresh
    )

    token = zoho_auth.get_access_token()

    assert token == "test_token"
    mock_refresh.assert_called_once()

def test_proactive_refresh(monkeypatch):
    monkeypatch.setattr(zoho_auth, "cached_access_token", "cached_token")
    monkeypatch.setattr(zoho_auth, "expires_at", int(time.time()) + 30)

    mock_refresh = Mock(return_value={
        "access_token": "test_token",
        "expires_in": 3600
    })

    monkeypatch.setattr(
        zoho_auth, "refresh_access_token", mock_refresh
    )

    token = zoho_auth.get_access_token()

    assert token == "test_token"
    mock_refresh.assert_called_once()