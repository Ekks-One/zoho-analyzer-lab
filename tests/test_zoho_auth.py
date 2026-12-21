import zoho_auth

def test_get_Access_token_reuse_cached_token():
    cached_token = "test_token"
    zoho_auth.get_access_token()