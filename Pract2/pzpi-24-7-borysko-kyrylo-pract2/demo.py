from types import SimpleNamespace as NS
from dataclasses import asdict
import extract_class_before as e1
import extract_class_after as e2
import method_object_before as m1
import method_object_after as m2
import factory_before as f1
import factory_after as f2
from test_refactoring import USER, FARM, STATION, TOKEN, source
from support import PlanningParameters, station_token_digest

print('1. Extract Class')
for module in (e1, e2):
    service = module.QueryService(None, None, USER, NS(farm_id=FARM))
    context, filters, position = service.resolve('stations', NS(cursor=None), [], {'metric': 'water'})
    print('filters:', filters, 'position:', position)

print('2. Replace Method with Method Object')
for module in (m1, m2):
    result = module.score_object(source(state='WARNING', trend='DOWN'), [{'id': 'issue-1'}], PlanningParameters())
    print('score:', result['score'], 'priority:', result['priority'])

print('3. Replace Constructor with Factory Method')
session = {station_token_digest(TOKEN): NS(id=STATION, farm_id=FARM)}
old = f1.IdentityService(session, None).device(TOKEN)
new = f2.IdentityService(session, None).device(TOKEN)
print('same identity:', asdict(old) == asdict(new))
