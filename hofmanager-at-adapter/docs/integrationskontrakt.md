# Integrationskontrakt

> **Status: offen — wird in M5 erarbeitet.** Dieses Dokument steht bereits hier, weil die
> Randbedingungen ab M1 gelten und nicht am Ende nachträglich hergestellt werden können.

## Ausgangslage

Die Architektur des anzudockenden FMS ist **unbekannt**: Sprache, Datenbank,
Authentifizierung, Mandantenfähigkeit, Geometriehaltung. `PLAN.md` §5 untersagt jede Annahme
darüber. Der Kontrakt wird deshalb so geschnitten, dass er ohne Kenntnis der Gegenseite
konsumierbar ist:

- Übergabe als **JSON über HTTP**, Beschreibung als OpenAPI-Spec.
- Geometrien als GeoJSON, CRS explizit im Datensatz — nie implizit.
- Keine Annahme über Schreibrichtung: Der Adapter **liefert**, er schreibt nicht in das FMS.
- Jede fachliche Aussage trägt ihre Quelle mit; ein konsumierendes System kann sie anzeigen,
  muss es aber nicht.

## Zu liefern in M5

- Endpunkte `/betrieb`, `/feldstuecke`, `/schlaege`, `/termine`, `/kataster-report`
- generierte OpenAPI-Spec
- Prosa-Beschreibung, was ein bestehendes FMS konsumieren müsste, ausdrücklich unter der
  Annahme, dass dessen Architektur unbekannt ist
- **Checkpoint:** Ein fremder Entwickler kann anhand dieses Dokuments andocken.

## Offene Fragen an die Gegenseite

Diese Punkte kann der Adapter nicht selbst entscheiden. Sie gehören in das erste
technische Gespräch, nicht in eine Annahme:

1. Führt das Zielsystem eine **zweistufige Flächenhierarchie** (Feldstück → Schlag) oder nur
   eine Ebene? Davon hängt ab, ob der Adapter aggregieren muss oder durchreichen kann.
   Siehe `docs/glossar-de-at.md` Zeile 3 und 7.
2. Welche **Betriebskennung** ist im Zielsystem der Primärschlüssel? Der Adapter schlüsselt
   auf die LFBIS-Betriebsnummer (Annahme A4 im README).
3. Ist das Zielsystem **mandantenfähig und mehrsprachig** gebaut? (`PLAN.md` §8, Punkt 5.)
4. In welchem **CRS** erwartet das Zielsystem Geometrien, und wofür verwendet es sie —
   Anzeige, Flächenberechnung oder Lenksystem? Diese Frage entscheidet in M2 über den
   Transformationsweg und darf nicht geraten werden (`PLAN.md` §5, „Koordinaten").
5. Wie werden **Fristen und Termine** im Zielsystem dargestellt, und ist dort Platz für den
   pflichtigen Quellen- und Haftungshinweis (`PLAN.md` §9.5)?
