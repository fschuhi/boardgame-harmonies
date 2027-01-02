# Glossar: Harmonies

Spalte „toml": Name, unter dem der Begriff in den Datendateien steht (immer englisch).

Spalte „Quelle":
- **belegt**: der deutsche Begriff steht so in deutschen Regelhilfen (Board Game Arena, hall9000)
- **Vorschlag**: unsere eigene Übersetzung, noch mit der Spielanleitung abzugleichen

## Spielmaterial

| Deutsch | English | toml | Quelle |
|---|---|---|---|
| gemeinsamer Spielplan | central board | `central_board` | belegt |
| persönlicher Spielplan (Seite A / Seite B) | personal board (side A / side B) | `board`, `side` | belegt |
| Feld (Sechseck auf dem persönlichen Spielplan) | cell (rulebook: space) | `cells` | belegt |
| Spielstein | token | Farbname, z.B. `"red"` | belegt |
| Dreierset (3 Spielsteine auf dem gemeinsamen Spielplan) | token set | Eintrag in `central_board` | Vorschlag |
| Beutel | pouch | nicht gespeichert | belegt |
| Stapel (Spielsteine auf einem Feld, von unten nach oben) | stack | `stack` | Vorschlag |
| Tierkarte | Animal card | `cards` | belegt |
| Auslage (5 offene Tierkarten) | card display | `card_display` | belegt |
| Nachziehstapel (verdeckte Tierkarten) | draw pile | nicht gespeichert | Vorschlag |
| Tierwürfel | Animal cube | `cubes`, `cubes_left` | belegt |
| Lebensraum (Muster unten auf der Tierkarte) | habitat | `habitat` | belegt |
| Wertungsübersicht | scoring aid | nicht gespeichert | belegt |
| Naturgeist (Karte, Variante für später) | Nature's Spirit card | `spirit_cards` | Vorschlag |
| Naturgeist-Würfel (durchsichtig, einer je Naturgeist) | Nature's Spirit cube | `cube` im Lebensraum | Vorschlag |
| Wertung eines Naturgeists | scoring | `scoring` | Vorschlag |
| Gruppe (verbundene Landschaften derselben Art) | group | `group`, `min_size`, `max_size` | Vorschlag |

## Bereiche eines Spielers

| Deutsch | English | toml | Quelle |
|---|---|---|---|
| Tierkarten in Arbeit (höchstens 4) | active Animal cards | `active_cards` | Vorschlag |
| abgeschlossene Tierkarten | completed Animal cards | `completed_cards` | belegt |

## Spielsteine und Landschaften

| Farbe | Colour | Landschaft | Landscape | Erlaubte Stapel |
|---|---|---|---|---|
| Blau | `blue` | Wasser (Seite A: Fluss, Seite B: Inseln) | water (river / islands) | nur einzeln |
| Grau | `grey` | Berg | mountain | 1 bis 3 graue |
| Braun | `brown` | Baumstamm | trunk | 1 bis 2 braune |
| Grün | `green` | Baum | tree | allein oder auf 1 bis 2 braunen |
| Gelb | `yellow` | Feld (Landschaft) | field | nur einzeln |
| Rot | `red` | Gebäude | building | auf 1 grauen, braunen oder roten |

Achtung: „Feld" ist im Deutschen doppelt belegt, als Sechseck (*cell*) und als gelbe Landschaft (*field*).

## Schritte einer Partie

| Deutsch | English | Bedeutung |
|---|---|---|
| Partie | game | alle Schritte von Anfang an, `games/*.txt` |
| `neu` | `new` | Dreierset oder Auslage auffüllen |
| `nimm` | `pull` | ein Dreierset nehmen |
| `lege` | `place` | einen Spielstein legen |
| `wähle` | `select` | eine Tierkarte aus der Auslage nehmen |
| `würfel` | `cube` | einen Tierwürfel setzen |
| Ausrichtung | orientation | ein Lebensraum, gedreht um Vielfache von 60 Grad |
| `ende` | `end` | den Zug beenden |
| `zurück` | `undo` | die letzte Zeile zurücknehmen |
| auf der Hand | hand | genommene, aber noch nicht gelegte Spielsteine |
| Aufbau, Zug, Auffüllen | setup, turn, refill | die Phasen (`phase`) |
