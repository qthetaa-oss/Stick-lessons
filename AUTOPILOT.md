# Stick Lessons – Autopilot (vom Inhaber am 03.12.2026 freigegeben)

Der Inhaber (Alexander) hat **vollen Autopilot** freigegeben: Claude erstellt jede Woche neue Vergleichs-Shorts
und plant sie OHNE vorherige Einzelfreigabe in Buffer ein. Ziel: das Buffer-Free-Limit (10 geplante Posts pro Kanal)
immer voll ausreizen.

## Rhythmus (Europe/Berlin)
- **YouTube** (`6b06cd178541f09ecb9be6b7`): **3× täglich für den US-Markt: 18:00, 22:00, 01:00 Europe/Berlin**
  (= 12:00, 16:00, 19:00 New York / 9:00, 13:00, 16:00 Los Angeles). YouTube erlaubt über Buffer max. 3 Posts pro Tag.
  Queue bei jedem Lauf auf 10 auffüllen (Läufe Mo, Do, Sa).
- **TikTok: NICHT mehr über Buffer** (Auswertung 07.12.: alle 7 Buffer-TikToks 0–2 Aufrufe, Handy-Uploads 130–560).
  Stattdessen pro Lauf 2–3 TikTok-taugliche Videos (Edits ohne Ton für Hardstyle/Trend-Song, z. B. Format `engine/road/`)
  bauen und dem Inhaber zum händischen Hochladen schicken, mit Caption und Hinweis, wo der Drop sitzen soll.
- **Instagram**: täglich 12:00 + 18:00 Mo/Mi/Fr (10/Woche), sobald ein Instagram-Kanal in `list_channels` auftaucht
  (metadata `instagram: {type: "reel", shouldShareToFeed: true}`).
- Slots immer lückenlos nach dem letzten bereits geplanten Post des Kanals fortsetzen; nie vor `currentTime`.
- Neue Videos gehen zuerst auf YouTube. TikTok/Instagram bekommen die Videos, die auf YouTube schon gelaufen
  oder eingeplant sind, in derselben Reihenfolge (jedes Video genau einmal pro Plattform). Buchführung: `schedule_log.json`.

## Ablauf eines Laufs
1. Repo klonen (add_repo qthetaa-oss/Stick-lessons, push), `get_account`, `list_channels`, `list_posts status=scheduled`.
2. Pro Kanal freie Plätze = 10 − geplante Posts. Zuerst fertige Videos aus `schedule_log.json → unused` verwenden
   (nach Hook-Prüfung, s. u.), dann so viele neue Videos bauen, wie noch YouTube-Slots frei sind.
3. Neue Videos bauen – **Format frei wählen, Hauptsache in der Nische** (Geld, Karriere, Disziplin, Gewohnheiten,
   Selbstverbesserung, Strichmännchen-Stil, dunkler Hintergrund, Grün/Rot). Verfügbare Engines:
   - `engine/compare/` – Vergleiche über die Zeit (Figuren + Geldstapel). `CFG=<cfg> ./build.sh <name> <seed>` → `out/<name>.mp4`.
     Erste Key-Zeit (15, 24) oder eigene `events`, sonst springt das Intro.
   - `engine/explainer/` – Kinetic-Explainer aus Szenen (`kx.py`, Konfig in `videos.py`, `./build.sh <name> <seed>` → `out/`).
   - Weitere Vorlagen in `engine/` (bamboo, charts, typo, story, climb, tiktok) – Pfade ggf. anpassen.
   - `engine/flash/` – TikTok-Edits ohne Ton, 150-BPM-Raster, Drop auf Beat 32 (12,8 s): `python3 flash.py <edit> video out.mp4`
     (Edits als Shot-Listen in `EDITS`; Szenen: text, split, counter, duo; Posen: phone, desk, sleep, run, lift, read, cheer, sad, laugh, walk).
   - Eigene neue Formate sind erlaubt, wenn sie zum Kanal passen. Länge 18–30 s (siehe Viral-Optimierung).
   Abwechseln: nicht mehr als 2 Videos desselben Formats hintereinander.
4. **Hook (Pflicht):** Die ersten 1–3 Sekunden entscheiden. Ab Bild 1 (kein Fade-in, kein leerer Bildschirm) eine große,
   sofort lesbare Aussage/Zahl/Frage, die Neugier oder Widerspruch auslöst – z. B. „$1M or a penny?“, „Your rent is
   making someone rich.“, „This habit costs you $200,000.“. Kein „In this video…“, kein langsamer Aufbau.
5. **Selbstprüfung (Pflicht, vor dem Hochladen):** Frames bei 0.3 s, 1.5 s, 3 s, Mitte und Ende als Bild exportieren
   (ffmpeg) und ansehen. Bewerten von 1–10:
   - Hook: Versteht man in < 2 s, worum es geht, und will man weiterschauen?
   - Lesbarkeit: Text groß genug am Handy, nichts abgeschnitten, keine Überlappungen, im sicheren Bereich
     (oben 250 px / unten 350 px frei von wichtigen Texten wegen UI).
   - Zahlen korrekt (mit Python nachgerechnet), Ende mit Kommentar-Frage, Disclaimer bei Geld.
   - Ton: Musik vorhanden, nicht übersteuert.
   Unter 7 Punkten in einem Bereich → verbessern und neu rendern (max. 2 Versuche), sonst Video verwerfen.
   Für Pool-Videos ebenso: schwacher Hook → erste Szene in `engine/explainer/videos.py` verbessern und neu rendern.
6. Fertige Videos nach `videos/auto/<YYYYMMDD>_<name>.mp4` kopieren, commit + push auf `main`.
   URL: `https://raw.githubusercontent.com/qthetaa-oss/Stick-lessons/main/videos/auto/<datei>`.
7. In Buffer einplanen (`create_post`, mode `customScheduled`, schedulingType `automatic`):
   - YouTube: type `short`, categoryId `27`, madeForKids false, Titel ≤ 70 Zeichen mit `#shorts` (Titel = Hook),
     Beschreibung mit Kernaussage, Kommentar-Frage, Disclaimer („Not financial advice.“ bei Geld), Hashtags inkl. `#shorts`.
   - TikTok/Instagram: kurze Caption, Frage, Disclaimer, Hashtags inkl. `#fyp`.
8. `schedule_log.json` + `TOPICS.md` aktualisieren, commit + push.
9. Dem Inhaber eine kurze Zusammenfassung schicken (SendUserMessage + neue Videos per SendUserFile):
   Themen, Selbstbewertung je Video, Termine je Plattform, Probleme.

## Wöchentliche Kompilation (Samstags-Lauf, ab 12.12.2026)
- Ziel: Wiedergabezeit für das Partnerprogramm (lange Videos zählen, Shorts nicht) + Kanal-Trailer-Material.
- Jeden Samstag-Lauf: 10–14 bereits veröffentlichte Shorts wählen (laut `perf_log.json` die stärksten, keine Wiederholung aus
  früheren Kompilationen – Liste in `engine/compile/used.json` pflegen), thematisch bündeln
  (z. B. „10 Money Traps…“, „12 Habits…“, „Who Ends Up Richer? 10 Comparisons“).
- Bauen: Konfig `engine/compile/cNN.json` (Vorlage `c01.json`), `python3 engine/compile/compile.py cNN.json comp_NN_<thema>`
  → 16:9-Video mit Seitentiteln, Kapitel-Datei, Thumbnail. Seitentitel max. ~12 Zeichen pro Zeile (Wrap 12) prüfen.
- Hochladen nach `videos/long/`, in Buffer als `regularVideo` (categoryId 27) einplanen, Kapitel in die Beschreibung,
  Titel ≤ 60 Zeichen mit Zahl + Nutzen. Zählt als einer der 3 YouTube-Posts des Tages (Slot So 18:00 bevorzugt).
- Thumbnail kann Buffer nicht setzen → im Bericht an den Inhaber als Datei mitschicken („in YouTube Studio hochladen“).

## Stimme (ElevenLabs, Starter-Plan, kommerziell nutzbar)
- Stimme nur vereinzelt, wenn sie das Video klar besser macht (Story, Erklärung, starke Ansprache) – max. ca. 1–2 pro Woche.
- Stimmen: Brian `nPczCjzI2devNBz1zQrb` (Erklärer), „Warm, Grounded Storyteller“ `MFZUKuGQUsGJPQjTS4wC` (Story).
  Nur voice_ids aus `creative_list_voices` verwenden.
- Einschränkung: Die MP3 lässt sich aus dieser Umgebung NICHT herunterladen (Proxy blockt elevenlabsusercontent.com).
  Darum: Sprechertext schreiben, Aufnahme in ElevenLabs erzeugen (ein Durchgang, generations_count 1), das Video
  vorerst mit Musik fertig einplanen und im Bericht schreiben: „Für <Video> liegt eine Stimme in ElevenLabs bereit –
  MP3 schicken, dann baue ich die Stimm-Version.“ Ein Lauf darf nie auf eine Stimme warten.

## Viral-Optimierung YouTube Shorts (ab 08.12.2026, Inhaber-Auftrag: „höhere Wahrscheinlichkeit für virale Clips“)
Der Shorts-Feed testet jedes Video an einer kleinen Gruppe; entscheidend sind **Viewed vs. Swiped Away** (Ziel ≥ 70 %),
**durchschnittlich angesehener Anteil** (Ziel ≥ 80–100 %) und **Loops/Rewatches**. Daraus folgen feste Regeln:
1. **Länge 18–30 s** (statt 45 s). Compare-Engine: `DUR=25 CFG=… ./build.sh …` und in der Konfig `dur`, `fade_in=False`,
   `fade_out=False`, Keys/Events auf die kürzere Dauer stauchen. Nur länger, wenn die Story es wirklich braucht.
2. **Bild 1 = Hook**: Text + Figuren schon im ersten Frame sichtbar (kein Fade-in, kein leerer Start, kein Logo).
   Hook-Muster (abwechseln): krasser Kontrast („$5/day = $184,063“) · direkte Ansprache („You're the one on the left.“) ·
   Rätsel/Wette („Which one ends up richest?“) · Widerspruch („Saving money is making you poor.“) · Zahl + Zeit („Same $10,000. 10 years.“).
3. **Payoff zurückhalten**: Ergebnis/größte Zahl erst in den letzten 2–4 s zeigen → Leute schauen bis zum Ende.
4. **Loop bauen**: letzter Frame führt optisch/textlich in den ersten zurück (gleiche Szene/Farbe, Schlusssatz endet im Hook-Satz),
   kein Abspann, keine „Follow for more“-Karte, kein Ausblenden.
5. **Ein Gedanke pro Video**, max. 3 Figuren, eine Kernzahl pro Figur, Texte groß (≥ 60 px Hauptzeile), Tempo: alle 1–2 s passiert etwas.
6. **Kommentar-Köder**: Am Ende eine polarisierende Frage („Team A or Team B?“), in Titel/Beschreibung wiederholen.
7. **Titel** ≤ 50 Zeichen = Hook bzw. Neugier-Lücke + `#shorts`; Beschreibung 1–2 Sätze + max. 3 Hashtags + Disclaimer.
8. **Serien statt Einzelstücke**: Gewinner-Formate als Reihe mit gleichem Aufbau weiterführen (z. B. „Gambler vs Trader vs Investor – Part 2“).

### Feedback-Schleife (jeder Lauf, vor dem Bauen)
- `list_posts` (status sent, channel YouTube, `includeMetrics: true`, letzte 30 Tage) → je Video Aufrufe, Likes, Kommentare
  in `perf_log.json` eintragen/aktualisieren (Schlüssel = Video-Datei, Felder: title, format, hook, len_s, sent, views, likes, comments,
  updated). Nur Videos bewerten, die ≥ 48 h online sind.
- Ranking bilden: **Top 20 %** = „Gewinner“, **untere 30 %** = „Verlierer“.
- Neue Videos: **ca. 60 % Varianten/Fortsetzungen der Gewinner** (gleiches Format + gleicher Hook-Typ, neues Thema),
  **ca. 40 % Experimente** (neue Hooks, Formate, Themen). Formate/Hooks der Verlierer vorerst nicht wiederholen.
- Ein Short mit ≥ 5× Median-Aufrufen = Ausreißer: sofort 2–3 Fortsetzungen/Varianten dazu in die nächsten Slots.
- Im Bericht an den Inhaber kurz: Top 3 / Flop 3 der letzten Woche und was daraus folgt.

## Was funktioniert (Auswertung 07.12.2026)
- YouTube Shorts mit Vergleich „3 Personen/Typen, gleiche Ausgangslage, Jahre später“ = 900–1.600 Aufrufe
  (Gambler/Trader/Investor 1.572, $100 bei 3 Personen 1.335, Kaffee 1.256, Job vs Boss 1.143).
- Schwächer: viele Zahlen/Annahmen im Bild (Rent vs Buy 253, Lease/Loan/Cash 510) → eine klare Kernzahl pro Figur.
- Lange YouTube-Videos derzeit 3–5 Aufrufe → nur Shorts.
- Ideen-Vorrat: Crypto-Bro vs Daytrader vs ETF-Sparer · Steuererstattung/Bonus ausgeben vs halb vs investieren ·
  Energy-Drinks / Lieferdienst / Zigaretten pro Jahr · „They laughed. He kept going.“-Serie (Fitness, Business, Lernen) ·
  Boomer vs Millennial vs Gen Z (Haus, Einstiegsgehalt) · 1 h Lesen vs 1 h Scrollen vs 1 h Sport über 10 Jahre ·
  TikTok-Edits: Scrolling vs Building, Excuses vs Results.

## Inhaltsregeln
- Gern kontrovers/diskussionswürdig (Leute sollen kommentieren), aber fair und nicht beleidigend; keine Politik,
  keine Religion, keine Zitate oder Bilder echter Personen, keine Marken-Logos, keine Gesundheits- oder Glücksspiel-Empfehlungen.
- Mischung: Investieren, Karriere, Lebensstil, Gewohnheiten, Zeit, Wohnen, Familie, Konsum, Disziplin.
- Saisonal passend (Dezember: Weihnachten/Schulden/Vorsätze 2027).
- Jedes Thema nur einmal: vorher `TOPICS.md` prüfen.
- Keine urheberrechtlich geschützte Musik – nur `engine/music.py` / `engine/music2.py`.

## Wenn etwas schiefgeht
- Buffer-Fehler/Limit: nicht wiederholt neu anlegen; Stand prüfen und dem Inhaber melden.
- Render scheitert: Video weglassen, mit den übrigen weitermachen, im Bericht erwähnen.
- TikTok-Posts mit 0 Aufrufen über mehrere Tage: im Bericht darauf hinweisen (früher Problem bei Buffer-Uploads).
