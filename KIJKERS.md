# Het testpubliek: losse kijkers die niets weten
Jij kunt je eigen video niet meer voor het eerst zien. Daarom kijken anderen, en die krijgen alleen wat een echte kijker krijgt.

- **Gemini kijkt eerst, dat is gratis**: `python3 kijkers.py <proef> videos/<id>`. Lukt dat, start dan GEEN agents, ook niet als extra mening. "LET OP" betekent dat 1 of 2 kijkers niet antwoordden: ga door met de rest. Alleen als het script "GEMINI NIET BESCHIKBAAR" zegt, start je losse agents (Agent-tool, `model: sonnet`, `subagent_type: Explore` als die er is, niet op de achtergrond) met alleen deze opdracht: "Read <bestand> and do exactly what it says. Reply with only the JSON." Het script noemt de bestanden. Zonder Gemini doe je alleen proef 1 en proef 3, en proef 3 met één agent (Fan): zo blijft de limiet heel. Zet zelf niets over de video in je opdracht. Bewaar de letterlijke reden straks als `proces.gemini` (nooit een sleutel); lukte Gemini, zet daar dan "keek mee". Zegt de reden "netwerk dicht" of "sleutel", probeer Gemini deze ronde dan niet nog eens.
- Kijkers geven nooit zelf een cijfer, ze zeggen wat ze DOEN. `render.py oordeel` rekent.
- Klachten zijn goud, smaak is een schatting. Zeggen 2 kijkers hetzelfde: oplossen. Zegt 1 het: alleen als jij het in de beelden terugziet. Echte kijkcijfers winnen altijd.
- Repareer meteen, alleen dat ene stuk. Daarna hooguit 1 keer opnieuw kijken, met `kijkers.py kijk videos/<id> <wie>` voor alleen de kijker die het eerst wegveegde. Nooit de hele video opnieuw.

**Proef 1, idee en tekst** (5b, voor het tekenen). `videos/<id>/proef/items.txt`: 7 gecontroleerde items in willekeurige volgorde, elk 1 zin, zonder nummers. `proef/script.txt`: de regels zoals ze klinken, 1 per regel. Dan `kijkers.py idee`. De 2 van `weg` vallen af, de sterkste van `doorsturen` wordt nummer 1 als je hem goed kunt laten zien. Verbeter de regels met een klacht.

**Proef 2, plaatjes en openingen** (6a). `render.py videos/<id> plaat`, `render.py videos/<id> arena`, dan `kijkers.py plaat`. Klopt `wat_is_het` niet met de inhoud: verbeter alleen die tekening. `eerste` wint de Arena.

**Proef 3, kijken als een echte kijker** (6b, voor het renderen). `render.py videos/<id> kijk`, dan `kijkers.py kijk`. Controleer zelf of `snapt_1s` klopt. Dan `render.py videos/<id> oordeel videos/<id>/kijkers.json <seconde waarop de afsluiter begint>`: dat geeft cijfer en kromme in `oordeel.json`.

**Proef 4, de echte video.** Gemini kijkt en luistert, bij de Uploader.
