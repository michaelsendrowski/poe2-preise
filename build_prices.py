"""Holt aktuelle Preise von poe.ninja. Aufruf: python3 build_prices.py [Liga] -> prices.js und preise.json
Geht etwas schief, bricht das Programm ab und die alten Dateien bleiben, wie sie sind."""
import datetime, json, os, re, sys, urllib.parse, urllib.request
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

def einzeln(antworten, divine):
    """Einzigartige Items und Tafeln: „Name|Basis“ (bei Tafeln „Name|Rare“) -> [Exalted, Zahl der Angebote]"""
    out = {}
    for d in antworten:
        assert d['core']['primary'] in ('divine', 'exalted'), d['core']['primary']
        kurs = divine if d['core']['primary'] == 'divine' else 1
        for l in d['lines']:
            wert = round((l.get('primaryValue') or 0) * kurs, 2); k = l['name'] + '|' + (l.get('variant') or l['baseType'])
            # Dieselbe Sache mehrfach (z. B. verderbt): die mit den meisten Angeboten zählt
            if wert > 0 and l.get('listingCount', 0) > out.get(k, [0, -1])[1]: out[k] = [wert, l.get('listingCount', 0)]
    return out

# Ohne die Währungen geht nichts, alles andere darf fehlen
PFLICHT = ('Currency', 'Essences', 'Ritual', 'Abyss', 'Forgemarks')
DAZU = ('Fragments', 'Runes', 'SoulCores', 'Idols', 'UncutGems', 'LineageSupportGems', 'Delirium', 'Breach', 'Expedition', 'Verisium')
EINZELN = ('UniqueWeapons', 'UniqueArmours', 'UniqueAccessories', 'UniqueFlasks', 'UniqueJewels', 'UniqueCharms', 'UniqueTablets', 'UniqueSanctumRelics', 'PrecursorTablets')

def versuche(pfad, liga, arten):
    gut = []
    for t in arten:
        try: gut.append(hole(pfad, league=liga, type=t))
        except (OSError, ValueError) as e: print('Ohne', t + ':', e)
    return gut

def main():
    # Die erste Liga der Liste ist die aktuelle
    liga = sys.argv[1] if len(sys.argv) > 1 else hole('leagues')[0]['id']
    handel, stash = 'exchange/current/overview', 'stash/current/item/overview'
    # Pflicht zuletzt, damit deren Kurs für 1 Divine gilt
    out = rechne(versuche(handel, liga, DAZU) + [hole(handel, league=liga, type=t) for t in PFLICHT])
    items = einzeln(versuche(stash, liga, EINZELN), out['Divine Orb'])
    p = json.dumps(dict(liga=liga, zeit=datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ'), divine=out['Divine Orb'], ex=out, items=items), indent=0)
    p = re.sub(r'\[\n([\d.]+),\n(\d+)\n\]', r'[\1, \2]', p)
    ort = os.path.dirname(os.path.abspath(__file__))
    for name, text in (('prices.js', '// Quelle: poe.ninja, Werte in Exalted Orbs\nwindow.PREISE=' + p + ';\n'), ('preise.json', p + '\n')):
        with open(os.path.join(ort, name + '.neu'), 'w') as f: f.write(text)
        os.replace(os.path.join(ort, name + '.neu'), os.path.join(ort, name))
    print(len(out), 'Preise und', len(items), 'Items,', liga + ', 1 Divine =', out['Divine Orb'], 'Exalted')

if __name__ == '__main__': main()
