"""python3 test_prices.py: prüft die Umrechnung ohne Internet"""
from build_prices import rechne
def antwort(haupt, rates, wert):
    items = [{'id': f'i{n}', 'name': f'Ding {n}'} for n in range(60)]
    return {'core': {'primary': haupt, 'rates': rates, 'items': [{'id': 'divine', 'name': 'Divine Orb'}]}, 'items': items,
            'lines': [{'id': i['id'], 'primaryValue': wert} for i in items] + [{'id': 'divine', 'primaryValue': 25}, {'id': 'fremd', 'primaryValue': 1}, {'id': 'i0', 'primaryValue': None}]}
a = rechne([antwort('divine', {'exalted': 300}, .5)]); assert a['Divine Orb'] == 300 and a['Ding 3'] == 150 and len(a) == 61
b = rechne([antwort('exalted', {'divine': .04}, 7)]); assert b['Divine Orb'] == 25 and b['Ding 3'] == 7
kurz = antwort('divine', {'exalted': 300}, .5); kurz['lines'] = kurz['lines'][:5]
try: rechne([kurz])
except AssertionError: print('ok')
else: raise SystemExit('Zu wenige Preise wurden angenommen')
