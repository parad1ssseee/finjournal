"""Generate per-installation local secrets, without printing them."""

import secrets
from pathlib import Path

if __name__ == "__main__":
    p = Path(".env")
    if p.exists():
        raise SystemExit("Existing .env preserved")
    pw = secrets.token_hex(24)
    broker = secrets.token_hex(24)
    text = (
        Path(".env.example")
        .read_text()
        .replace("REPLACE_WITH_RANDOM_SECRET_32_OR_MORE", secrets.token_hex(40))
        .replace("REPLACE@db", pw + "@db")
        .replace("REPLACE@broker", broker + "@broker")
    )
    with p.open("x") as out:
        out.write(text + f"DB_PASSWORD={pw}\nMQ_PASSWORD={broker}\n")
