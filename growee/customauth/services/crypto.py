import secrets


def create_token_key():
    return secrets.token_hex(32)
