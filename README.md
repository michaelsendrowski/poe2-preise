# PoE2-Preise

Preise für Path of Exile 2, etwa stündlich von [poe.ninja](https://poe.ninja) geholt. Werte in Exalted Orbs.

- Die Preise liegen auf dem Zweig `preise` in `preise.json`.
- `build_prices.py` holt sie. Schlägt das fehl, bleiben die letzten Preise liegen.

## Preise in einer eigenen Seite benutzen

- Adresse: `https://raw.githubusercontent.com/michaelsendrowski/poe2-preise/preise/preise.json`, ohne Anmeldung. Eine Seite im Browser darf sie direkt mit `fetch` laden.
- Inhalt: `liga` (Name), `zeit` (Abruf, UTC), `divine` (1 Divine in Exalted), `ex` (englischer Name der Währung und ihr Wert in Exalted), `items` („Name|Basis“ einzigartiger Items oder „Name|Rare“ bei Tafeln, dazu Wert in Exalted und Zahl der Angebote), `verlauf` (gleiche Namen: gehandelte Stückzahl, Messwährung, Punkte der letzten 7 Tage in Prozent).
- Beim Start und dann höchstens stündlich laden.
- Nur übernehmen, wenn `zeit` neuer ist, `divine` über 1 liegt, mindestens 50 Preise da sind und alle über 0 liegen.
- Die letzten guten Preise merken. Ohne Internet oder bei Fehlern gelten sie weiter, ganz ohne gemerkte gelten die mitgelieferten aus `prices.js`.
- Das Alter aus `zeit` anzeigen, ab zwei Tagen als alt.

Fanprojekt, nicht von Grinding Gear Games und nicht von poe.ninja.
