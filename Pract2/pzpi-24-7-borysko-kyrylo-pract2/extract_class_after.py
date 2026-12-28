from datetime import datetime
from uuid import UUID
from support import ApiError, ReadRepository, CursorCodec


def plain_filters(values):
    return {k: (v.isoformat() if isinstance(v, datetime) else str(v) if isinstance(v, UUID) else v)
            for k, v in values.items()}


class CursorPagination:
    def __init__(self, cursors):
        self.cursors = cursors

    def context(self, kind, user_id, access):
        return {"kind": kind, "user": str(user_id), "farm": str(access.farm_id) if access else None}

    def resolve(self, base, params, query_keys, filters):
        if params.cursor is not None:
            if set(query_keys) - {"cursor", "limit"}:
                raise ApiError(400, "INVALID_CURSOR", "Разом із курсором дозволено лише limit.")
            context, position = self.cursors.decode(params.cursor, base)
            return context, context["filters"], position
        context = {**base, "filters": plain_filters(filters)}
        return context, context["filters"], None

    def next_cursor(self, context, position):
        return self.cursors.encode(context, position)


class QueryService:
    def __init__(self, session, settings, user_id, access=None):
        self.session, self.user_id, self.access = session, user_id, access
        self.read = ReadRepository(session)
        self.pagination = CursorPagination(CursorCodec(settings))

    @property
    def cursors(self):
        return self.pagination.cursors

    @cursors.setter
    def cursors(self, value):
        self.pagination.cursors = value

    def context(self, kind):
        return self.pagination.context(kind, self.user_id, self.access)

    def resolve(self, kind, params, query_keys, filters):
        return self.pagination.resolve(self.context(kind), params, query_keys, filters)

    def next_cursor(self, context, position):
        return self.pagination.next_cursor(context, position)
