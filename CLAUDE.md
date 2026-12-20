# Stick Lessons – Arbeitsanweisung für Claude

Kanal: **Stick Lessons** (TikTok @stick.lessons, YouTube „Stick Lessons“, Instagram folgt).
Minimalistische Strichmännchen-Videos im Hochformat 1080×1920, 30 fps, englische Bildschirmtexte,
dunkler Hintergrund, Akzentfarbe Grün (#39E58C), Rot (#EB4848) für Verlust.

## Ablauf (vom Kanalinhaber festgelegt)
1. Der Inhaber sagt, dass neue Videos erstellt werden sollen (ggf. mit Format/Thema).
2. Claude baut die Videos und schickt sie zur Ansicht.
3. **Erst nach ausdrücklicher Freigabe** lädt Claude sie nach `videos/` hoch (commit + push auf `main`)
   und plant sie in Buffer ein (Organisation „My organization“).
4. Video-URL für Buffer: `https://raw.githubusercontent.com/qthetaa-oss/Stick-lessons/main/videos/<datei>.mp4`

## Buffer
- TikTok-Kanal: `6b06cc588541f09ecb9be19b`, YouTube-Kanal: `6b06cd178541f09ecb9be6b7`
- Free-Plan: max. 10 geplante Posts pro Kanal gleichzeitig.
- Standard-Rhythmus: Mo/Mi/Fr 18:30 Europe/Berlin, mode `customScheduled`.
- YouTube: type `short`, categoryId `27` (Education), Titel mit `#shorts`.
- Jede Caption endet mit Disclaimer bei Geld-Themen („Not financial advice.“).

## Formate / Vorlagen (`engine/`)
- `money/` – drei (oder zwei) Figuren, Geldstapel, Jahreszähler (`videos.py` enthält alle Konfigurationen, `build.sh <name>` rendert).
- `bamboo/` – zwei Panels, einer gibt auf, Durchbruch beim anderen.
- `charts/` – „X vs Y vs Z“ mit drei Schreibtischen und Charts.
- `typo/` – schwarz-weiße Kinetic Typography mit Mini-Figur.
Hinweis: Die Skripte enthalten noch absolute Pfade (`/home/claude/vid…`); vor dem Rendern anpassen.

## Bereits veröffentlicht
- 01_compound_interest: TikTok manuell durch den Inhaber gepostet (nicht erneut auf TikTok einplanen).

## Eingeplant am 25.11.2026 (Buffer, je 18:30)
- YouTube 01: 25.11. · 02: 26.11. (vorgezogen, TikTok ebenso) · · 08: 30.11. · 03: 02.12. · 09: 04.12. · 04: 07.12. · 10: 09.12. · 05: 11.12. · 06: 14.12. · 07: 16.12.
- TikTok: dieselben Termine ab 27.11. (ohne 01)
- Nächster freier Termin: Fr 18.12.2026

## Ton
- Jedes Video bekommt Hintergrundmusik aus `engine/music.py` (selbst erzeugtes Piano, lizenzfrei).
- Mischung (vom Inhaber freigegeben): Effekte volume 0.9, Musik volume 0.33, danach loudnorm I=-14 TP=-1.5.
- Aktuelle Upload-Dateien mit Musik liegen in `videos/v2/`.

## Stimme (ElevenLabs)
- Stimme: „Crystal Erickson“ (voice_id 0SPbwsQMh0YMtHHFcLu7), Modell eleven_v4. Claude kann die MP3 nicht selbst laden (Proxy blockt elevenlabsusercontent.com): der Inhaber lädt die gewählte Variante herunter und schickt sie.
- Bisher nur 08_bamboo mit Stimme (`videos/v3/08_bamboo_voice.mp4`). ElevenLabs-Konto im Free-Plan → Quellenangabe „Voice: ElevenLabs“ in der Caption; bei Monetarisierung auf Starter wechseln.

## TikTok-Schnitte (ab 26.11.2026)
- TikTok-Analyse: Ø Wiedergabe nur 12 s von 45 s → kürzere Schnitte (≈28 s), großer Aufhänger ab Bild 1 (kein Fade-in), größere Texte.
- Vorlage: `engine/tiktok/tt.py` (Konfiguration `coffee_tt`), Engine-Option `fade_in=False`, Captions mit t0=0 erscheinen sofort.
- 03_coffee: TikTok-Schnitt `videos/tiktok/03_coffee_tiktok.mp4` am 26.11. auf TikTok UND YouTube sofort gepostet (vorgezogen vom 02.12.).
- Geplant: übrige Videos ebenso umbauen + deutscher Test – erst nach Freigabe des Inhabers.

## Neu am 27.11.2026
- YouTube ab 28.11. täglich 18:30 (Inhaber-Wunsch: fast täglich auf YouTube). Reihenfolge: 08, 09, 04, 10, 05, 06, 07 (bis 4.12.).
- TikTok: Inhaber lädt Videos händisch hoch (Buffer-Uploads bekamen 0 Aufrufe). TikTok-Posts in Buffer nicht automatisch nutzen, ohne Rücksprache.
- Neue Ladung (noch NICHT freigegeben): discipline_climb (`engine/climb/climb.py`) + 6 Geld-Videos im Kurzformat (`engine/tiktok/tt2.py`: eating_out, subscriptions, phone, lottery, smoking, kid).
- Edit-Format (`engine/edits/edit.py`): Schwarz-Weiß-Geld-Edit, Schnitte auf 120 BPM, eigene Grafiken; nur TikTok, händisch vom Inhaber hochgeladen (money_edit, 27.11.).

- Story-Format (`engine/story/story.py`): 2D-Strichmännchen in 3D-artigen Kulissen (Büro Nacht/Regen/Morgen, Dach), Texte oben, Laptop-UI; Inhaber spricht Audio selbst ein. Erstes Video: story_one_hour (27.11.), vom Inhaber gut bewertet.

## Bibliothek (27.11.2026)
- Alle bisher erstellten Videos (finale Versionen) liegen nummeriert in `videos/library/` (01–23), vom Inhaber zum Herunterladen/manuellen Posten (u. a. Instagram) gewünscht.

## Trend-Ladung 27.11.2026 (noch NICHT freigegeben)
- Neue Vorlage `engine/explainer/` (kx.py = Engine mit Szenen/Elementen, videos.py = 13 Konfigurationen, build.sh <name> <seed>).
- 13 Text-Videos ohne Stimme (Musik): black_friday, christmas_debt, no_buy, week_52, pay_yourself, rules_2027, first_100k, emergency_fund, bnpl, rule_72, cost_per_use, price_in_hours, systems_goals.
- Dazu 13 ElevenLabs-Aufnahmen (Stimme Brian, voice_id nPczCjzI2devNBz1zQrb) im Flow NxsLXvL69JPvQlWQD6Ay; Inhaber lädt MP3s herunter → Video per `Video(scenes, timings=...)` an Stimme anpassen (Pausen per silencedetect).
- first_million mit Stimme: `/home/claude/vid9/first_million_voice.mp4` (53 s).
- Luxus-Edits (`engine/edits/lux.py`, `build_lux.sh <edit> [song|silent]`, Tempo in `lux_cfg.json`): time_edit (28 s) + silence_edit (26,7 s), Uhren/Trading/Autos/Geld, Schnitte auf 90 BPM für Wu-Tang „C.R.E.A.M.“; ohne Ton exportiert, Inhaber legt Song in TikTok selbst drunter (nur TikTok, wegen Musikrechten).
- Stimme fertig: black_friday + christmas_debt (`engine/explainer/out_vo/`, Zeiten in `timings.json`).
- Beat-genaue Edits (27.11.): Songs in /home/claude/songs (Beat-Erkennung `beats.py`, Raster `grid.py`), `build_song.sh <edit> <song> <drop> <subdiv> <name>`. time_edit + Memory Reboot (Inhaber-Favorit), every_arc + Metamorphosis (Winter Arc → „Every arc, no off-season“), long_game + Hans Zimmer „Time“. Neue Szenen in `engine/edits/lux_more.py`. Songs urheberrechtlich geschützt → nur TikTok, Song idealerweise über TikTok-Bibliothek.
- Farb-Edits (28.11.): dezente Farbgebung per `GRADE` in lux_more.py (Duotone je Edit). ghost_mode + Nemzzz „I've Been Ghosting You“ (ab 0:07), vice_city + GTA-VI „Flower In A Hurricane“ (ab 0:47), money_rain + VTORNIK „Money Rain (Phonk Remix)“ (ab 0:18), underdog + Eminem „Sing for the Moment“ (ab 4:28).
- 3D-Stil (28.11.): eigener numpy-SDF-Raymarcher `engine/sdf3d/` (sdf3d.py, sets.py, room.py), Video `habits3d.py` (Habits-Video, 7 Kapitel), Hintergründe gecacht in `cache/`, Render resumierbar über `run_chunks.sh i k` → `chunks/`. Stimme „Warm, Grounded Storyteller“ (voice_id MFZUKuGQUsGJPQjTS4wC), Ton-Zusammenbau `build_audio_h3d.py <mp3>`.
- Story „The Kid in the Back Row“ (16:9, Stimme Brian, Lofi aus `engine/music2.py`): `engine/edits/story5.py`, final `out/story_back_row_v2.mp4`, Thumbnails A/B.
- ElevenLabs jetzt Starter-Plan (kommerzielle Lizenz, keine Quellenangabe mehr nötig).

## Neu am 02.12.2026 – Vergleichs-Shorts v4 (freigegeben, eingeplant)
- 8 Videos in `videos/v4/` (Konfig `engine/money/videos4.py`): penny, college, rent_buy, wedding, salary, car_pay, job_vs_boss, early_night.
- Neuer Rhythmus (Inhaber): YouTube 2×/Tag 05:00 + 15:00, TikTok 3×/Woche 12:00 (Mo/Mi/Fr) über Buffer.
- YouTube: 2.12 15h penny · 3.12 college/rent_buy · 4.12 wedding/salary · 5.12 car_pay/job_vs_boss · 6.12 05_mattress/06_car · 7.12 07_raise + 15h early_night (per Erinnerung nach Limit-Freigabe).
- TikTok 12:00: 4.12 penny · 7.12 rent_buy · 9.12 wedding · 11.12 college · 14.12 09 · 16.12 04 · 18.12 10 · 21.12 05 · 23.12 06 · 25.12 07.
- Stand 03.12.: TikTok-Queue auf 10/Woche umgestellt (4.12.–10.12.), college auf YouTube 8.12. 05:00. Offen für TikTok: siehe schedule_log.json → tiktok_next.

## Neu am 02.12.2026 – 1970 vs TODAY (freigegeben)
- `videos/v5/1970_vs_today.mp4` (31 s, heller Hintergrund, Sound-Effekte ohne Musik), Skript `engine/v5/make_1970.py`. Daten: US Census (Einkommen 1970 $8,730 / 2024 $83,730; neues Haus $23,400 / $420,300).
- YouTube: ersetzt den Post 3.12. 05:00 (college übersprungen). Am 3.12. gesendet: https://www.youtube.com/shorts/xWxvOkXVT_U
- college neu eingeplant: YouTube 8.12. 05:00.

## Autopilot (ab 03.12.2026)
- Inhaber hat vollen Autopilot freigegeben (Format frei in der Nische, starker Hook 1–3 s, Selbstprüfung, Stimme vereinzelt): siehe `AUTOPILOT.md` (Ablauf, Rhythmus, Regeln). Engine: `engine/compare/` (`CFG=<cfg> ./build.sh <name> <seed>`).
- YouTube ab 08.12. 3× täglich für US-Markt: 18:00, 22:00, 01:00 Berlin (max. 3/Tag erlaubt), Autopilot-Läufe Mo/Do/Sa 19:36. TikTok ab 07.12. NICHT mehr über Buffer (0 Aufrufe) – Inhaber lädt händisch hoch; geplante Buffer-TikToks gelöscht. Instagram noch nicht verbunden.

## Autopilot 07.12.2026
- 8 YouTube-Shorts eingeplant; am 08.12. auf US-Slots umgestellt (8.12. 18:00 bis 11.12. 01:00), nächster freier Slot 11.12. 18:00. Neue Konfig `engine/compare/videos5.py` (bonus, one_hour, resolution).
- Neue TikTok-Edit-Engine `engine/flash/flash.py` (scroll_build, excuses, kept_going), Dateien `videos/auto/tiktok_20261207_*.mp4`.

## 08.12.2026 – Kompilation + Kanal-Paket
- Erste Kompilation `videos/long/comp_01_money_lessons.mp4` (8:40, 16:9, 13 Lektionen), Buffer YouTube regularVideo 11.12. 18:00. Thumbnail `videos/long/comp_01_money_lessons_thumb.jpg` muss der Inhaber in Studio hochladen.
- Engine `engine/compile/compile.py`; ab 12.12. jeden Samstag eine Kompilation (siehe AUTOPILOT.md).
- Kanal-Paket in `channel/` (Banner 2560×1440, Avatar, Beschreibung, Keywords, Playlists) – Inhaber lädt hoch.

## PAUSIERT seit 10.12.2026
- Der Stick-Lessons-YouTube-Kanal ist nicht mehr mit Buffer verbunden. „My organization“ enthält jetzt nur noch zeitlose.zeilen (IG/TikTok/YT), das Limit liegt bei 3 Kanälen.
- Die geplante Aufgabe „Stick Lessons Autopilot“ (trig_01HKFbDm2d5naGXjAPU89hHL) hat der Inhaber pausieren lassen (deaktiviert, nicht gelöscht). Zum Fortsetzen: Kanal wieder verbinden und Aufgabe aktivieren.
- Niemals Stick-Lessons-Inhalte auf den zeitlose.zeilen-Kanälen einplanen.
