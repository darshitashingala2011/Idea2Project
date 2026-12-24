
import os

from dotenv import load_dotenv
from cryptography.fernet import Fernet
from authlib.integrations.starlette_client import OAuth

load_dotenv()

GITHUB_CLIENT_ID = os.getenv("GITHUB_CLIENT_ID")
GITHUB_CLIENT_SECRET = os.getenv("GITHUB_CLIENT_SECRET")
GITHUB_REDIRECT_URI = os.getenv("GITHUB_REDIRECT_URI")
GITHUB_TOKEN_ENCRYPTION_KEY = os.getenv("GITHUB_TOKEN_ENCRYPTION_KEY")


if not all([
    GITHUB_CLIENT_ID,
    GITHUB_CLIENT_SECRET,
    GITHUB_REDIRECT_URI,
    GITHUB_TOKEN_ENCRYPTION_KEY
]):
    raise ValueError("GitHub configuration missing in .env")


oauth = OAuth()

oauth.register(
    name="github",
    client_id=GITHUB_CLIENT_ID,
    client_secret=GITHUB_CLIENT_SECRET,
    authorize_url="https://github.com/login/oauth/authorize",
    access_token_url="https://github.com/login/oauth/access_token",
    api_base_url="https://api.github.com/",
    client_kwargs={
        "scope": "read:user user:email repo"
    }
)


fernet = Fernet(GITHUB_TOKEN_ENCRYPTION_KEY.encode())


def encrypt_github_token(token: str):
    return fernet.encrypt(token.encode()).decode()


def decrypt_github_token(encrypted_token: str):
    return fernet.decrypt(encrypted_token.encode()).decode()
