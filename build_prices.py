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

def haeufigste(antworten, divine):
    """Je Item „Name|Basis“ der Eintrag mit den meisten Angeboten, falls es dieselbe Sache mehrfach gibt (z. B. verderbt)"""
    out = {}
    for d in antworten:
        assert d['core']['primary'] in ('divine', 'exalted'), d['core']['primary']
        kurs = divine if d['core']['primary'] == 'divine' else 1
        for l in d['lines']:
            wert = round((l.get('primaryValue') or 0) * kurs, 2); k = l['name'] + '|' + (l.get('variant') or l['baseType'])
            if wert > 0 and l.get('listingCount', 0) > out.get(k, (0, {'listingCount': -1}))[1].get('listingCount', 0): out[k] = (wert, l)
    return out

def einzeln(antworten, divine):
    """Einzigartige Items und Tafeln: „Name|Basis“ (bei Tafeln „Name|Rare“) -> [Exalted, Zahl der Angebote]"""
    return {k: [wert, l.get('listingCount', 0)] for k, (wert, l) in haeufigste(antworten, divine).items()}

def kurve(l):
    s = l.get('sparkline') or l.get('sparkLine') or {}; punkte = [p if p is None else round(p, 1) for p in s.get('data') or []]
    return punkte if s.get('totalChange') is not None and sum(p is not None for p in punkte) > 1 else []

def verlaeufe(tausch, angebote, divine):
    """Verlauf in Prozent zu jedem Preis: Name -> [gehandelte Stückzahl, gemessen in, Punkte]. Bei Items sind die ersten beiden leer.
    poe.ninja misst den Verlauf im meistgehandelten Paar, bei der Divine Orb also zum Beispiel in Chaos."""
    out = {}
    for d in tausch:
        names = {i['id']: i['name'] for i in d['items'] + d['core']['items']}
        for l in d['lines']:
            if l['id'] not in names or not l.get('primaryValue'): continue
            stueck = (l.get('volumePrimaryValue') or 0) / l['primaryValue']
            out[names[l['id']]] = [round(stueck, 1 if stueck < 10 else None), l.get('maxVolumeCurrency') or '', kurve(l)]
    for k, (_, l) in haeufigste(angebote, divine).items():
        if kurve(l): out[k] = [None, '', kurve(l)]
    return out

def als_text(p):
    """Eine Zeile je Preis, damit Änderungen lesbar bleiben"""
    j = lambda x: json.dumps(x)
    return '{\n' + ',\n'.join(j(k) + ': ' + ('{\n' + ',\n'.join(j(a) + ': ' + j(b) for a, b in v.items()) + '\n}' if isinstance(v, dict) else j(v)) for k, v in p.items()) + '\n}'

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
    tausch = versuche(handel, liga, DAZU) + [hole(handel, league=liga, type=t) for t in PFLICHT]; angebote = versuche(stash, liga, EINZELN)
    out = rechne(tausch); items = einzeln(angebote, out['Divine Orb'])
    verlauf = {k: v for k, v in verlaeufe(tausch, angebote, out['Divine Orb']).items() if k in out or k in items}
    p = als_text(dict(liga=liga, zeit=datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ'), divine=out['Divine Orb'], ex=out, items=items, verlauf=verlauf))
    ort = os.path.dirname(os.path.abspath(__file__))
    for name, text in (('prices.js', '// Quelle: poe.ninja, Werte in Exalted Orbs\nwindow.PREISE=' + p + ';\n'), ('preise.json', p + '\n')):
        with open(os.path.join(ort, name + '.neu'), 'w') as f: f.write(text)
        os.replace(os.path.join(ort, name + '.neu'), os.path.join(ort, name))
    print(len(out), 'Preise und', len(items), 'Items,', liga + ', 1 Divine =', out['Divine Orb'], 'Exalted')

if __name__ == '__main__': main()
