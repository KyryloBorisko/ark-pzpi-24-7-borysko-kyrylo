import unittest
from types import SimpleNamespace as NS
from dataclasses import asdict
from uuid import UUID
from datetime import datetime, timezone
import extract_class_before as e1
import extract_class_after as e2
import method_object_before as m1
import method_object_after as m2
import factory_before as f1
import factory_after as f2
from support import ApiError, PlanningParameters, station_token_digest

USER = UUID(int=1)
FARM = UUID(int=2)
STATION = UUID(int=3)
TOKEN = 'iot_' + 'a' * 43  # Синтетичний токен, не облікові дані.


def source(metric='water_level_pct', state='NORMAL', trend='FLAT', weekly=None,
           count=3, excluded=0, reason='BELOW_MINIMUM'):
    daily = dict(id='d-'+metric, state=state, trend=trend, usable_count=count,
                 excluded_count=excluded, reason_codes=[reason])
    week = dict(daily, id='w-'+metric, trend=weekly or trend)
    return {metric: dict(id='run-'+metric, findings=dict(daily=daily, weekly=week),
                         parameters={'thresholds': {metric: {'minimum': 20, 'maximum': None}}})}


class ExtractClassTests(unittest.TestCase):
    def services(self, access=True):
        args = (None, None, USER, NS(farm_id=FARM) if access else None)
        return e1.QueryService(*args), e2.QueryService(*args)

    def test_first_page(self):
        filters = {'id': STATION, 'at': datetime(2026, 1, 1, tzinfo=timezone.utc)}
        values = [s.resolve('stations', NS(cursor=None), [], filters) for s in self.services()]
        self.assertEqual(*values)
        self.assertEqual(values[0][1]['id'], str(STATION))
        self.assertIsNone(values[0][2])

    def test_next_page(self):
        results = []
        for s in self.services():
            context, _, _ = s.resolve('stations', NS(cursor=None), [], {'x': 1})
            token = s.next_cursor(context, [str(STATION)])
            results.append(s.resolve('stations', NS(cursor=token), ['limit'], {}))
        self.assertEqual(*results)
        self.assertEqual(results[0][2], [str(STATION)])

    def test_cursor_extra_filter(self):
        for s in self.services():
            with self.assertRaises(ApiError) as error:
                s.resolve('stations', NS(cursor='test'), ['metric_code'], {})
            self.assertEqual(error.exception.code, 'INVALID_CURSOR')

    def test_wrong_context(self):
        for s in self.services():
            token = s.next_cursor(s.context('farms') | {'filters': {}}, [])
            with self.assertRaises(ApiError) as error:
                s.resolve('stations', NS(cursor=token), [], {})
            self.assertEqual(error.exception.status, 400)

    def test_no_farm(self):
        for s in self.services(False):
            self.assertIsNone(s.context('farms')['farm'])


class MethodObjectTests(unittest.TestCase):
    def compare(self, sources, expected, issues=(), parameters=PlanningParameters()):
        old = m1.score_object(sources, issues, parameters)
        new = m2.score_object(sources, issues, parameters)
        self.assertEqual(old, new)
        self.assertEqual(new['score'], expected)
        return new

    def test_normal(self): self.compare(source(), 0)
    def test_warning(self): self.compare(source(state='WARNING'), 60)
    def test_stale(self): self.compare(source(state='STALE', trend='DOWN'), 40)
    def test_no_data(self): self.compare(source(state='NO_DATA'), 45)
    def test_confirmed_trend(self): self.compare(source(trend='DOWN'), 15)
    def test_unconfirmed_trend(self): self.compare(source(trend='DOWN', weekly='FLAT'), 0)
    def test_insufficient_trend(self): self.compare(source(trend='DOWN', count=2), 0)
    def test_issues_and_cap(self):
        r = self.compare(source(state='WARNING', trend='DOWN'), 100,
                         [{'id': 'b'}, {'id': 'a'}], PlanningParameters(water_level_score=90))
        self.assertEqual(r['priority'], 'CRITICAL')
    def test_multiple_metrics(self):
        self.compare(source(state='WARNING') | source('soil_moisture_pct', 'WARNING'), 60)
    def test_quality_exclusions(self):
        r = self.compare(source(excluded=1), 0)
        self.assertIn(m1.ACTIONS['QUALITY_EXCLUSIONS'], r['recommended_actions'])
    def test_invalid_warning(self):
        for module in (m1, m2):
            with self.assertRaisesRegex(ValueError, 'WARNING'):
                module.score_object(source(state='WARNING', reason='OTHER'), [], PlanningParameters())


class FactoryTests(unittest.TestCase):
    def test_valid_station(self):
        digest = station_token_digest(TOKEN)
        session = {digest: NS(id=STATION, farm_id=FARM)}
        old = f1.IdentityService(session, None).device(TOKEN)
        new = f2.IdentityService(session, None).device(TOKEN)
        self.assertEqual(asdict(old), asdict(new))
        self.assertEqual(new.station_id, STATION)
        self.assertEqual(new.farm_id, FARM)
        self.assertEqual(new.digest, digest)

    def test_unknown_station(self):
        for module in (f1, f2):
            with self.assertRaises(ApiError) as error:
                module.IdentityService({}, None).device(TOKEN)
            self.assertEqual(error.exception.status, 401)
            self.assertEqual(error.exception.code, 'INVALID_CREDENTIALS')

    def test_bad_token(self):
        for module in (f1, f2):
            with self.assertRaises(ApiError) as error:
                module.IdentityService({}, None).device('bad')
            self.assertEqual(error.exception.status, 401)


if __name__ == '__main__':
    unittest.main()
