# Quellenregister

> Jede Quelle, auf die sich Glossar (`docs/glossar-de-at.md`) oder später Regeldateien
> (`rules/**`) berufen, steht **hier** mit ID, URL und Datum. Wer eine Quelle nicht in dieser
> Liste findet, darf sie nicht zitieren. Umgekehrt gilt: eine Regel ohne Quelle wird von der
> Regel-Engine abgelehnt (PLAN.md §5, M3).

## Prüfstatus-Konvention

| Status | Bedeutung |
|---|---|
| `INDEX` | URL stammt wörtlich aus einem Suchmaschinen-Treffer. Der **Inhalt** des Dokuments wurde **nicht** geöffnet. |
| `GELESEN` | Dokument wurde geöffnet; zitierte Aussagen stehen nachweislich darin. |
| `BEOBACHTET` | Kein Webdokument, sondern ein vorliegendes Artefakt (z. B. eine Exportdatei). Aussagen daraus sind unmittelbar nachgelesen, gelten aber nur für dieses eine Exemplar. Von `scripts/check_quellen.py` übersprungen. |
| `TOT` | URL war beim letzten Lauf von `scripts/check_quellen.py` nicht erreichbar. |

**Stand aller Einträge: 2026-07-27.**

> ⚠️ **Wichtige Einschränkung zum aktuellen Stand.** Alle Einträge stehen auf `INDEX`.
> Der Entwicklungscontainer routet ausgehendes HTTPS über einen Policy-Proxy, der sämtliche
> hier gelisteten Hosts mit `403` ablehnt (`ama.at`, `bev.gv.at`, `bmluk.gv.at`, `ris.bka.gv.at`,
> `gesetze-im-internet.de`, `statistik.at`, …). Es konnte deshalb **kein** Dokument geöffnet und
> **keine** URL per HTTP geprüft werden. Die URLs sind unverändert aus Suchtreffern übernommen,
> also nicht erfunden — aber auch nicht verifiziert.
> `scripts/check_quellen.py` liegt bereit und setzt die Spalte `geprueft_am` / `status`, sobald
> er in einer Umgebung mit freiem Netzzugang läuft. **Vor Auslieferung an Dritte muss dieser Lauf
> erfolgt sein** (Definition of Done, PLAN.md §7).
>
> Konsequenz für M0: Die Spalte „Erläuterung" im Glossar enthält nur, was aus den
> Suchtreffer-Auszügen belegbar ist. Alles darüber hinaus ist als `UNBELEGT` markiert
> statt aus Modellwissen ergänzt.

---

## AT — Agrarmarkt Austria (AMA)

| ID | Titel | URL | gefunden am | Status |
|---|---|---|---|---|
| `Q-AMA-MFA-2026` | Merkblatt Mehrfachantrag 2026, Stand Oktober 2025 (Version 1) | https://www.ama.at/media/u04mg4l1/merkblatt_mfa2026_v1_druckversion_endgueltig.pdf | 2026-07-27 | INDEX |
| `Q-AMA-MFA-MB` | Übersichtsseite Merkblätter / Handbücher Mehrfachantrag (u. a. „Feldstücknutzungsarten; Schlagnutzungsarten; Codes; Begrünungsvarianten") | https://www.ama.at/fachliche-informationen/mehrfachantrag/merkblaetter | 2026-07-27 | INDEX |
| `Q-AMA-KOND-2026` | Merkblatt Konditionalität, Stand Jänner 2026 | https://www.ama.at/media/hkidy4as/konditionalitaet_merkblatt_2026_03.pdf | 2026-07-27 | INDEX |
| `Q-AMA-GIS` | INVEKOS-GIS (eAMA, Technische Hilfe) | https://www.ama.at/fachliche-informationen/eama-das-internetserviceportal/technische-hilfe/invekos-gis | 2026-07-27 | INDEX |
| `Q-AMA-GIS-HB` | Benutzerhandbuch Online-Erfassung INVEKOS-GIS (Version 3.2, 2022) | https://www.ama.at/media/0nllw2mx/gis_handbuch_2022_version_32.pdf | 2026-07-27 | INDEX |
| `Q-AMA-AZ-2024` | Merkblatt Ausgleichszulage (AZ) 2024 | https://www.ama.at/media/awmmqo44/merkblatt-az-2024-2-0.pdf | 2026-07-27 | INDEX |
| `Q-AMA-ALM-INFO` | Informationsblatt Almen & Gemeinschaftsweiden 2021 | https://www.ama.at/media/jbjlwppg/01_07_informationsblatt_almen_und_gemeinschaftsweiden_2021.pdf | 2026-07-27 | INDEX |
| `Q-AMA-ALM-RIND` | Merkblatt Alm-/Weidemeldung RINDER, Juni 2024 | https://www.ama.at/media/v2onw5zx/merkblatt_alm_weidemeldung_rinder_juni_2024.pdf | 2026-07-27 | INDEX |

## AT — Bundesministerium (BMLUK) / ÖPUL

| ID | Titel | URL | gefunden am | Status |
|---|---|---|---|---|
| `Q-BML-OEPUL-SRL` | Sonderrichtlinie ÖPUL 2023 (PDF) | https://www.bmluk.gv.at/dam/jcr:d2051318-e7ad-4f9f-b5d0-1a4c173be001/SRL_OEPUL_2023.pdf | 2026-07-27 | INDEX |
| `Q-BML-OEPUL-LP` | Sonderrichtlinie ÖPUL 2023 (inklusive Öko-Regelungen) — Landingpage | https://info.bml.gv.at/sonderrichtlinie-oepul | 2026-07-27 | INDEX |
| `Q-BML-OEPUL-SP` | Schwerpunkte im ÖPUL 2023 | https://www.bmluk.gv.at/themen/landwirtschaft/gemeinsame-agrarpolitik-foerderungen/nationaler-strategieplan/oepul-landingpage/oepul-subsites/schwerpunkte-oepul2023.html | 2026-07-27 | INDEX |
| `Q-BML-INVEKOS` | Invekos / Invekos-GIS (BMLUK) | https://www.bmluk.gv.at/themen/landwirtschaft/gemeinsame-agrarpolitik-foerderungen/gap-bis-2022/direktzahlungen-bis-2022/Invekos.html | 2026-07-27 | INDEX |

## AT — Bundesamt für Eich- und Vermessungswesen (BEV)

| ID | Titel | URL | gefunden am | Status |
|---|---|---|---|---|
| `Q-BEV-KATSERVICE` | Katasterservice (kataster.bev.gv.at) | https://www.bev.gv.at/Services/Geoinformationsdienste/Services/Katasterservice.html | 2026-07-27 | INDEX |
| `Q-BEV-DKM` | Katastralmappe und Sachdaten digital (DKM) | https://www.bev.gv.at/Services/Produkte/Kataster-und-Verzeichnisse/Katastralmappe-und-Sachdaten-digital.html | 2026-07-27 | INDEX |
| `Q-BEV-KAT-ERL` | Katastralmappe, Grundstücks- und Eigentümerverzeichnis — Erläuterungen (V2.4.2) | https://www.bev.gv.at/dam/jcr:fa9e7d06-b863-418b-8525-7ec034ad26a3/BEV_B_KA_Katastralmappe_Verzeichnisse_V2.4.2.pdf | 2026-07-27 | INDEX |
| `Q-BEV-GISGRID` | GIS-Grid (NTv2-Transformationsgitter MGI ↔ ETRS89) | https://www.bev.gv.at/Services/Produkte/Grundlagenvermessung/GIS-Grid.html | 2026-07-27 | INDEX |
| `Q-BEV-GISGRID-2021` | GIS-Grid 2021 — Metadatensatz | https://data.bev.gv.at/geonetwork/srv/api/records/b0d6c12c-bb04-402d-ad5c-10109949d891 | 2026-07-27 | INDEX |
| `Q-BEV-ETRS89-MGI` | Verbesserte Transformation zwischen ETRS89 und MGI | https://www.bev.gv.at/Presse/Aktuelles/Verbesserte-Transformation-ETRS89-MGI.html | 2026-07-27 | INDEX |
| `Q-BEV-BODENSCH` | Österreichische Bodenschätzung — Allgemeine Information (Stand 2015) | https://www.bev.gv.at/dam/jcr:eea74edf-ffe5-4131-81d2-5cec62b3b475/Allgemeine_Information_ueber_die_Finanzbodenschaetzung_Stand_2015.pdf | 2026-07-27 | INDEX |

## AT — sonstige Behörden und Register

| ID | Titel | URL | gefunden am | Status |
|---|---|---|---|---|
| `Q-STAT-LFR` | Land- und forstwirtschaftliches Register (Statistik Austria) | https://www.statistik.at/statistiken/land-und-forstwirtschaft/land-und-forstwirtschaftliches-register | 2026-07-27 | INDEX |
| `Q-STAT-LFBIS-PDF` | LFBIS-Betriebsnummer (Merkblatt, Statistik Austria) | https://www.statistik.at/fileadmin/pages/113/LFBIS_Betriebsnummer.pdf | 2026-07-27 | INDEX |
| `Q-STAT-VIS` | Verbrauchergesundheitsinformationssystem (VIS) — Statistik Austria | https://www.statistik.at/datenbanken/vis-verbrauchergesundheitsinformationssystem | 2026-07-27 | INDEX |
| `Q-VGH-VIS` | Verbrauchergesundheitsinformationssystem / Veterinärinformationssystem (VIS) | https://www.verbrauchergesundheit.gv.at/tiere/vis.html | 2026-07-27 | INDEX |
| `Q-SVS` | SVS — Sozialversicherung der Selbständigen | https://www.svs.at/cdscontent/?contentid=10007.816825&portal=svsportal | 2026-07-27 | INDEX |
| `Q-BMF-BODENSCH` | Land- und forstwirtschaftliches Vermögen / Bodenschätzung (BMF) | https://www.bmf.gv.at/themen/steuern/immobilien-grundstuecke/grundbesitzabgaben-einheitsbewertung/land-und-forstwirtschaftliches-vermoegen-bodenschaetzung.html | 2026-07-27 | INDEX |
| `Q-RIS-LPG` | Landpachtgesetz, geltende Fassung (RIS) | https://www.ris.bka.gv.at/GeltendeFassung.wxe?Abfrage=Bundesnormen&Gesetzesnummer=10010330 | 2026-07-27 | INDEX |
| `Q-RIS-NAPV` | Nitrat-Aktionsprogramm-Verordnung, geltende Fassung (RIS) | https://www.ris.bka.gv.at/GeltendeFassung.wxe?Abfrage=Bundesnormen&Gesetzesnummer=20012132 | 2026-07-27 | INDEX |

## AT — Interessenvertretung, Fachstellen

| ID | Titel | URL | gefunden am | Status |
|---|---|---|---|---|
| `Q-LKO-OEKL2026` | ÖKL-Richtwerte für die Maschinenselbstkosten 2026 (LK Österreich) | https://www.lko.at/%C3%B6kl-richtwerte-f%C3%BCr-die-maschinenselbstkosten-2026-sind-erh%C3%A4ltlich+2400+4359436 | 2026-07-27 | INDEX |
| `Q-LKO-EAMA-LEITF` | Leitfaden eAMA (Pincode-Anforderung, Ausdruck von Hofkarte …) | https://www.lko.at/media.php?filename=download%3D%2F2015.08.04%2F1438688664946973.pdf&rn=Leitfaden+eAMA.pdf | 2026-07-27 | INDEX |
| `Q-OEKL-RW` | ÖKL-Richtwerte (Projektseite) | https://oekl.at/projekt/oekl-richtwerte/ | 2026-07-27 | INDEX |
| `Q-OEKL-BER` | Berechnungsgrundlagen der ÖKL-Richtwerte | https://oekl.at/richtwerte-online/berechnungsgrundlagen-der-oekl-richtwerte/ | 2026-07-27 | INDEX |
| `Q-KTN-ALM` | Neue Flächenreferenz auf Almen und Hutweiden (LK Kärnten) | https://ktn.lko.at/neue-fl%C3%A4chenreferenz-auf-almen-und-hutweiden+2400+3747439 | 2026-07-27 | INDEX |
| `Q-LKNOE-SKN` | Pflanzenschutz-Sachkundeausweis beantragen (LK Niederösterreich) | https://noe.lko.at/pflanzenschutz-sachkundeausweis-beantragen+2400+2679207 | 2026-07-27 | INDEX |
| `Q-LKNOE-NAPV` | Nitrat-Aktionsprogramm-Verordnung NAPV 2023 (LK Niederösterreich) | https://noe.lko.at/nitrat-aktionsprogramm-verordnung-napv-2023+2400+3703538 | 2026-07-27 | INDEX |
| `Q-AGES-SKN` | Pflanzenschutzmittel-Sachkundenachweis (AGES) | https://www.ages.at/ages/veranstaltungen/pflanzenschutzmittel-psm-sachkundenachweis | 2026-07-27 | INDEX |
| `Q-NOE-NAPV` | Nitrat-Aktionsprogramm-Verordnung — NAPV (Land Niederösterreich) | https://www.noe.gv.at/noe/Wasser/landwirtschaft_nitrat.html | 2026-07-27 | INDEX |
| `Q-OOE-PSM` | Voraussetzungen für die Anwendung von Pflanzenschutzmitteln (Land Oberösterreich) | https://www.land-oberoesterreich.gv.at/17937.htm | 2026-07-27 | INDEX |
| `Q-BIOS-VIS` | VIS-Antrag bei Zukauf konventioneller Tiere (BIOS-Biokontrollservice) | https://www.bios-kontrolle.at/neuigkeiten/vis-antrag-tierzukauf/ | 2026-07-27 | INDEX |

## DE — Bund, Länder, Fachstellen

| ID | Titel | URL | gefunden am | Status |
|---|---|---|---|---|
| `Q-DE-LPACHTVG` | Landpachtverkehrsgesetz (LPachtVG) | https://www.gesetze-im-internet.de/lpachtvg/BJNR020750985.html | 2026-07-27 | INDEX |
| `Q-DE-DUEV` | Düngeverordnung (DüV) — Inhaltsverzeichnis | https://www.gesetze-im-internet.de/d_v_2017/ | 2026-07-27 | INDEX |
| `Q-DE-SVLFGG` | Gesetz zur Errichtung der SVLFG (SVLFGG) | https://www.gesetze-im-internet.de/svlfgg/BJNR057910012.html | 2026-07-27 | INDEX |
| `Q-DE-SVLFG` | Die SVLFG (Selbstdarstellung) | https://www.svlfg.de/die-svlfg | 2026-07-27 | INDEX |
| `Q-DE-HITIER` | Rinder-Datenbank (HI-Tier — Herkunftssicherungs- und Informationssystem Tiere) | https://www.hi-tier.de/info03.html | 2026-07-27 | INDEX |
| `Q-DE-BMLEH` | BMLEH — Ackerbau / Düngung | https://www.bmleh.de/DE/themen/landwirtschaft/pflanzenbau/ackerbau/duengung.html | 2026-07-27 | INDEX |
| `Q-LWK-NRW-FB` | Feldblöcke (Landwirtschaftskammer Nordrhein-Westfalen) | https://www.landwirtschaftskammer.de/foerderung/feldblock/ | 2026-07-27 | INDEX |
| `Q-LWK-NRW-FV` | Hinweise zum Ausfüllen des Flächenverzeichnisses (LWK NRW) | https://www.landwirtschaftskammer.de/foerderung/formulare/merkblaetter/mb-sammelantrag-2016-flaechenverzeichnis-hinweise.pdf | 2026-07-27 | INDEX |
| `Q-SLA-ANDI` | Flächenbearbeitung in ANDI (SLA Niedersachsen) | https://www.sla.niedersachsen.de/andi/hilfe/fl/flaechen-174774.html | 2026-07-27 | INDEX |
| `Q-SLA-AUSF` | Hinweise zur Bearbeitung der Anlagen zum Sammelantrag (SLA Niedersachsen) | https://www.sla.niedersachsen.de/download/128178/Ausfuellhinweise_Anlagen.pdf | 2026-07-27 | INDEX |
| `Q-SMUL-GIS` | InVeKoS Online GIS — Nutzeranleitung (Sachsen) | https://www.smul.sachsen.de/gis-online/download/gis-online_Nutzeranleitung.pdf | 2026-07-27 | INDEX |
| `Q-ADV-LK` | Liegenschaftskataster (AdV — Arbeitsgemeinschaft der Vermessungsverwaltungen) | https://www.adv-online.de/AdV-Produkte/Liegenschaftskataster/ | 2026-07-27 | INDEX |
| `Q-LGL-ALKIS` | ALKIS (LGL Baden-Württemberg) | https://www.lgl-bw.de/Produkte/Liegenschaftskataster/ALKIS/index.html | 2026-07-27 | INDEX |
| `Q-LFL-SKN` | Pflanzenschutz-Sachkundenachweis (LfL Bayern) | https://www.lfl.bayern.de/ips/recht/054922/ | 2026-07-27 | INDEX |
| `Q-KTBL-PRESSE` | Neue KTBL-Veröffentlichungen (KTBL) | https://www.ktbl.de/service/presse/pressemeldung/neue-ktbl-veroeffentlichungen | 2026-07-27 | INDEX |

## Beobachtete Artefakte

Kein Webdokument, sondern eine vorliegende Datei. Aussagen daraus sind unmittelbar
nachgelesen — sie gelten aber **nur für dieses eine Exemplar** und begründen keine
Regel über Betriebe, Betriebstypen oder Antragsjahre hinweg.

| ID | Titel | URL | gefunden am | Status |
|---|---|---|---|---|
| `Q-REF-EAMA-2026` | eAMA-Flächenexport (Feldstücksliste), Förderart MFA2026, Exportzeitstempel 2026-07-06. Enthält echte Betriebsdaten und liegt daher **nicht** im Repository; die abgelesene Struktur steht in `docs/eama-export-schema.md`. Die URL ist der XML-Namensraum der Datei, kein abrufbares Dokument. | http://feldstuecksliste.gsc.services.ama.at/2016/ | 2026-07-28 | BEOBACHTET |
| `Q-REF-GRUNDSTUECKE-2026` | eAMA-„Feldstücksliste mit Grundstücken", Förderart MFA 2026, 22 Seiten, erstellt 2026-07-29, Datenbasis KORREKTUR / IN BEARBEITUNG. Enthält Namen, Betriebs- und Grundstücksnummern und liegt daher **nicht** im Repository; die abgelesene Struktur steht in `docs/kataster-quelle-schema.md`. Die URL verweist auf das Portal, aus dem das Dokument stammt — nicht auf das Dokument selbst. | https://www.eama.at/ | 2026-07-29 | BEOBACHTET |

## Sekundärquellen (nur als Hilfsbeleg, nie als alleiniger Beleg für Rechtsinhalte)

| ID | Titel | URL | gefunden am | Status |
|---|---|---|---|---|
| `Q-WIKI-FELDBLOCK` | Feldblock (Wikipedia) | https://de.wikipedia.org/wiki/Feldblock | 2026-07-27 | INDEX |
| `Q-WIKI-LFBIS` | Land- und forstwirtschaftliches Betriebsinformationssystem (Wikipedia) | https://de.wikipedia.org/wiki/Land-_und_forstwirtschaftliches_Betriebsinformationssystem | 2026-07-27 | INDEX |
| `Q-WIKI-KTBL-DS` | KTBL-Datensammlungen (Wikipedia) | https://de.wikipedia.org/wiki/KTBL-Datensammlungen | 2026-07-27 | INDEX |
| `Q-WIKI-BKZ` | Bodenklimazahl (Wikipedia) | https://de.wikipedia.org/wiki/Bodenklimazahl | 2026-07-27 | INDEX |
| `Q-WIKI-BWZ` | Bodenwertzahl (Wikipedia) | https://de.wikipedia.org/wiki/Bodenwertzahl | 2026-07-27 | INDEX |
