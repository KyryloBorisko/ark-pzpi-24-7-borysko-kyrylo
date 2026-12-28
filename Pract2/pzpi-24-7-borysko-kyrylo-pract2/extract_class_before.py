# Вибрані методи QueryService з Task2/services.py; решту методів опущено.
from datetime import datetime
from uuid import UUID
from support import ApiError, ReadRepository, CursorCodec


def plain_filters(values):
    return {k: (v.isoformat() if isinstance(v, datetime) else str(v) if isinstance(v, UUID) else v)
            for k, v in values.items()}


class QueryService:
    def __init__(self, session, settings, user_id, access=None):
        self.session, self.user_id, self.access = session, user_id, access
        self.read = ReadRepository(session)
        self.cursors = CursorCodec(settings)

    def context(self, kind):
        return {"kind": kind, "user": str(self.user_id), "farm": str(self.access.farm_id) if self.access else None}

    def resolve(self, kind, params, query_keys, filters):
        base = self.context(kind)
        if params.cursor is not None:
            if set(query_keys) - {"cursor", "limit"}:
                raise ApiError(400, "INVALID_CURSOR", "Разом із курсором дозволено лише limit.")
            context, position = self.cursors.decode(params.cursor, base)
            return context, context["filters"], position
        context = {**base, "filters": plain_filters(filters)}
        return context, context["filters"], None

    def next_cursor(self, context, position):
        return self.cursors.encode(context, position)
