# Filmformaat

Formaat (JSON): {"lucht":["#boven","#onder"],"deeltjes":"geen|bellen|stof|sneeuw|regen|vonken|sterren|mist|bladeren","decor":[...],"delen":[...],"shots":[...]}
Coördinaten: midden van het beeld is 0,0. Zichtbaar bij zoom 1: x -540..540, y -900..1020. Houd het onderwerp tussen y -350 en 330 (daarboven staat de titel, daaronder de ondertitels). Het onderwerp is 700 tot 1000 breed.
decor: 3 tot 5 lagen {"id","diepte","shots":[nummers waarin hij zichtbaar is, weglaten = altijd],"svg"} getekend van x -1000..1000 en y -1400..1400. diepte .2 = ver weg (wordt vanzelf onscherp), 1 = zelfde vlak als het onderwerp (grond), 1.5 = vlak voor de lens. Teken grond door tot y 1400. Decor loopt links en rechts vanzelf gespiegeld door.
delen: 6 tot 16 onderdelen {"id","ouder","x","y","leven","kracht","fase","svg"}, van achter naar voor. Alles in dezelfde coördinaten getekend, zodat het op zijn plek precies aansluit. x,y is het draaipunt (het gewricht). ouder = onderdeel waar het aan vastzit; alles wat bij het onderwerp hoort heeft een ouder, zodat niets los zweeft. Delen overlappen elkaar ruim bij het gewricht. Ogen zitten IN de svg van de kop, nooit als los deel. Ook voorwerpen, tweede dieren, mensen in silhouet, water, vuur of een andere toestand van het onderwerp zijn delen (wisselen gaat met zichtbaarheid 0 en 1).
leven (gaat altijd door): stil, golf (buigt als een staart of vis vanaf het draaipunt), adem, zwaai, zweef, tril, puls, draai, stap (poten). kracht 0-4.
shots: 3 of 4 stuks {"bij","camera","anim","kracht","fx","kreet"}. bij = de exacte 2 tot 3 woorden uit de zin waarop dit shot begint (eerste shot: weglaten). Alle t loopt van 0 tot 1 binnen het shot.
camera: [[t,x,y,zoom],...] zoom 1 tot 3. anim: {"id van deel of decor":[[t,dx,dy,graden,schaalx,schaaly,zichtbaar],...]}; een deel houdt zijn laatste stand in het volgende shot. kracht: {"id":getal} past leven aan in dit shot.
fx: [{"soort":"klap|flits|spetter|stof|ring|bliksem|glans|stroom|straal|gloed|snelheid|schok|donker","t","x","y","x2","y2","maat","duur","kleur","volg"}]. stroom = deeltjes die van x,y naar x2,y2 stromen; straal = harde waterstraal; bliksem gaat van x,y naar x2,y2. kreet: {"t","tekst"} groot Engels woord of getal in beeld, max 12 tekens, max 2 shots.

## Stijl
Tekenstijl: Gebruik `k.stijl` uit huis.json. Gebruik verlopen (linearGradient/radialGradient met eigen defs per svg), licht van boven, donkere onderkant, een lichte rand en fijne textuur. Geen tekst, geen logo's, geen bekende personages, geen herkenbare echte personen, geen gore. Enkele aanhalingstekens in de svg.
