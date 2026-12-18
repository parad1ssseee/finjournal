from collections import defaultdict, deque
from threading import Lock
from time import time
from uuid import uuid4

import jwt
from argon2 import PasswordHasher
from argon2.exceptions import VerificationError
from psycopg.errors import UniqueViolation

from ..domain.model import Fault


class Auth:
    def __init__(self, settings):
        self.secret = settings.jwt_secret.get_secret_value()
        self.hasher = PasswordHasher()
        self.placeholder = self.hasher.hash(str(uuid4()))
        self.rate = settings.login_rate
        self.buckets: dict = defaultdict(deque)
        self.lock = Lock()

    def throttle(self, address):
        with self.lock:
            q = self.buckets[address]
            now = time()
            while q and q[0] < now - 60:
                q.popleft()
            if len(q) >= self.rate:
                raise Fault("rate")
            q.append(now)

    def issue(self, owner):
        now = int(time())
        return {
            kind: jwt.encode(
                dict(sub=str(owner), typ=kind, iat=now, exp=now + ttl, jti=str(uuid4())),
                self.secret,
                algorithm="HS256",
            )
            for kind, ttl in [("access", 900), ("refresh", 604800)]
        }

    def verify(self, token, kind):
        try:
            data = jwt.decode(
                token,
                self.secret,
                algorithms=["HS256"],
                options={"require": ["exp", "iat", "typ", "sub", "jti"]},
            )
            if data["typ"] != kind:
                raise Fault("auth")
            return int(data["sub"])
        except (jwt.InvalidTokenError, ValueError):
            raise Fault("auth") from None

    def register(self, db, data):
        try:
            row = db.execute(
                "INSERT INTO accounts(login,password_hash) VALUES(%s,%s) RETURNING id",
                (data.login, self.hasher.hash(data.password)),
            ).fetchone()
        except UniqueViolation:
            raise Fault("duplicate") from None
        return row["id"], self.issue(row["id"])

    def login(self, db, data):
        row = db.execute(
            "SELECT id,password_hash FROM accounts WHERE login=%s", (data.login,)
        ).fetchone()
        try:
            self.hasher.verify(row["password_hash"] if row else self.placeholder, data.password)
        except VerificationError:
            raise Fault("auth") from None
        if not row:
            raise Fault("auth")
        return self.issue(row["id"])
