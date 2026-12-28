# Локальні замінники залежностей для демонстрації без БД і JWT.
from dataclasses import dataclass
from datetime import datetime
from uuid import UUID
import hashlib
import re

class ApiError(Exception):
    def __init__(self, status, code, message, details=None):
        self.status, self.code, self.message = status, code, message
        self.details = details or {}

class ReadRepository:
    def __init__(self, session):
        self.session = session

class CursorCodec:
    # Імітує лише інтерфейс encode/decode. Не є захищеним токеном!
    def __init__(self, settings):
        self.settings = settings

    def encode(self, context, position):
        return context, position

    def decode(self, token, base):
        context, position = token
        if any(context.get(k) != v for k, v in base.items()):
            raise ApiError(400, 'INVALID_CURSOR', 'Некоректний курсор або його контекст.')
        return context, position

class IdentityRepository:
    def __init__(self, session):
        self.session = session

    def station_by_digest(self, digest):
        return self.session.get(digest)

# Функція з Task2/security.py.
def station_token_digest(token: str) -> str:
    if not re.fullmatch(r"iot_[A-Za-z0-9_-]{43,100}", token):
        raise ApiError(401, "INVALID_CREDENTIALS", "Некоректні облікові дані станції.")
    return hashlib.sha256(token.encode("ascii")).hexdigest()

@dataclass(frozen=True)
class PlanningParameters:
    water_level_score: int = 60
    soil_moisture_score: int = 35
    air_temperature_score: int = 30
    stale_score: int = 40
    no_data_score: int = 45
    trend_bonus: int = 15
    issue_bonus: int = 20
