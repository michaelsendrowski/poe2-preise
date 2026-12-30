"""python3 test_prices.py: prüft die Umrechnung ohne Internet"""
import json
from build_prices import als_text, einzeln, rechne, verlaeufe
def antwort(haupt, rates, wert):
    items = [{'id': f'i{n}', 'name': f'Ding {n}'} for n in range(60)]
    return {'core': {'primary': haupt, 'rates': rates, 'items': [{'id': 'divine', 'name': 'Divine Orb'}]}, 'items': items,
            'lines': [{'id': i['id'], 'primaryValue': wert} for i in items] + [{'id': 'divine', 'primaryValue': 25}, {'id': 'fremd', 'primaryValue': 1}, {'id': 'i0', 'primaryValue': None}]}
a = rechne([antwort('divine', {'exalted': 300}, .5)]); assert a['Divine Orb'] == 300 and a['Ding 3'] == 150 and len(a) == 61
b = rechne([antwort('exalted', {'divine': .04}, 7)]); assert b['Divine Orb'] == 25 and b['Ding 3'] == 7
u = lambda n, b, w, z, **x: dict(name=n, baseType=b, primaryValue=w, listingCount=z, **x)
c = einzeln([{'core': {'primary': 'divine'}, 'lines': [u('A', 'Ring', 2, 5), u('A', 'Ring', 9, 1, corrupted=True), u('T', 'T', .5, 7, variant='Rare'), u('leer', 'Ring', None, 3)]}], 300)
assert c == {'A|Ring': [600, 5], 'T|Rare': [150, 7]}, c
t = antwort('divine', {'exalted': 300}, .5); t['lines'][0].update(volumePrimaryValue=100, maxVolumeCurrency='chaos', sparkline={'totalChange': 5, 'data': [0, None, 5.04]})
v = verlaeufe([t], [{'core': {'primary': 'divine'}, 'lines': [u('A', 'Ring', 2, 5, sparkLine={'totalChange': 1, 'data': [0, 1]}), u('A', 'Ring', 9, 1, sparkLine={'totalChange': 9, 'data': [0, 9]}), u('B', 'Ring', 9, 1, sparkLine={'totalChange': None, 'data': [None]})]}], 300)
assert v['Ding 0'] == [200, 'chaos', [0, None, 5.0]] and v['Ding 1'] == [0, '', []] and v['A|Ring'] == [None, '', [0, 1]] and 'B|Ring' not in v, v
p = dict(liga='x', divine=3.5, ex={'a "b"': 1}, verlauf=v); assert json.loads(als_text(p)) == p
kurz = antwort('divine', {'exalted': 300}, .5); kurz['lines'] = kurz['lines'][:5]
try: rechne([kurz])
except AssertionError: print('ok')
else: raise SystemExit('Zu wenige Preise wurden angenommen')
