from dataclasses import dataclass
from uuid import UUID
from support import ApiError, IdentityRepository, station_token_digest


@dataclass(frozen=True)
class DeviceIdentity:
    station_id: UUID
    farm_id: UUID
    digest: str

    @classmethod
    def from_station(cls, station, digest):
        return cls(station.id, station.farm_id, digest)


class IdentityService:
    def __init__(self, session, settings):
        self.repo = IdentityRepository(session)
        self.session, self.settings = session, settings

    def device(self, token):
        digest = station_token_digest(token)
        station = self.repo.station_by_digest(digest)
        if station is None:
            raise ApiError(401, "INVALID_CREDENTIALS", "Некоректні облікові дані станції.")
        return DeviceIdentity.from_station(station, digest)
