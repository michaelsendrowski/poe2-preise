"""Holt aktuelle Preise von poe.ninja. Aufruf: python3 build_prices.py [Liga] -> prices.js und preise.json
Geht etwas schief, bricht das Programm ab und die alten Dateien bleiben, wie sie sind."""
import datetime, json, os, sys, urllib.parse, urllib.request
BASIS = 'https://poe.ninja/poe2/api/economy/'

def hole(pfad, **q):
    r = urllib.request.Request(BASIS + pfad + ('?' + urllib.parse.urlencode(q) if q else ''), headers={'User-Agent': 'PoE2-Crafthelfer/1.0'})
    with urllib.request.urlopen(r, timeout=20) as a: return json.load(a)

def rechne(antworten):
    """Alle Werte in Exalted Orbs. poe.ninja rechnet je nach Liga in Divine oder in Exalted."""
    out = {}
    for d in antworten:
        core = d['core']; haupt = core['primary']
        assert haupt in ('divine', 'exalted'), haupt
        ex = core['rates']['exalted'] if haupt == 'divine' else 1
        out['Divine Orb'] = ex if haupt == 'divine' else round(1 / core['rates']['divine'], 2)
        names = {i['id']: i['name'] for i in d['items'] + core['items']}
        for l in d['lines']:
            if l.get('primaryValue') and l['id'] in names and l['id'] != 'divine': out[names[l['id']]] = round(l['primaryValue'] * ex, 2)
    out = {k: v for k, v in out.items() if v > 0}
    assert len(out) >= 50 and out['Divine Orb'] > 1, 'Zu wenige oder unsinnige Preise'
    return out

def main():
    # Die erste Liga der Liste ist die aktuelle
    liga = sys.argv[1] if len(sys.argv) > 1 else hole('leagues')[0]['id']
    out = rechne([hole('exchange/current/overview', league=liga, type=t) for t in ('Currency', 'Essences', 'Ritual', 'Abyss', 'Forgemarks')])
    p = json.dumps(dict(liga=liga, zeit=datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ'), divine=out['Divine Orb'], ex=out), indent=0)
    ort = os.path.dirname(os.path.abspath(__file__))
    for name, text in (('prices.js', '// Quelle: poe.ninja, Werte in Exalted Orbs\nwindow.PREISE=' + p + ';\n'), ('preise.json', p + '\n')):
        with open(os.path.join(ort, name + '.neu'), 'w') as f: f.write(text)
        os.replace(os.path.join(ort, name + '.neu'), os.path.join(ort, name))
    print(len(out), 'Preise,', liga + ', 1 Divine =', out['Divine Orb'], 'Exalted')

if __name__ == '__main__': main()
