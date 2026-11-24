"""Run once in the project root. Existing configuration is preserved."""
import base64
import os
import secrets

if __name__ == "__main__":
    with os.fdopen(os.open(".env", os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600), "w") as out:
        print("DB_PASSWORD="+secrets.token_hex(32), "JWT_SECRET="+secrets.token_urlsafe(48),
              "ENCRYPTION_KEY="+base64.urlsafe_b64encode(secrets.token_bytes(32)).decode(),sep="\n",file=out)
