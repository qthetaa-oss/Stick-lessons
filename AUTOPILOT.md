# Stick Lessons – Autopilot (vom Inhaber am 03.12.2026 freigegeben)

Der Inhaber (Alexander) hat **vollen Autopilot** freigegeben: Claude erstellt jede Woche neue Vergleichs-Shorts
und plant sie OHNE vorherige Einzelfreigabe in Buffer ein. Ziel: das Buffer-Free-Limit (10 geplante Posts pro Kanal)
immer voll ausreizen.

## Rhythmus (Europe/Berlin)
- **YouTube** (`6b06cd178541f09ecb9be6b7`): täglich 05:00 + 15:00 (14/Woche). Queue bei jedem Lauf auf 10 auffüllen.
- **TikTok** (`6b06cc588541f09ecb9be19b`): täglich 12:00 + zusätzlich 18:00 Mo/Mi/Fr (10/Woche).
- **Instagram**: gleicher Rhythmus wie TikTok, sobald ein Instagram-Kanal in `list_channels` auftaucht
  (metadata `instagram: {type: "reel", shouldShareToFeed: true}`).
- Slots immer lückenlos nach dem letzten bereits geplanten Post des Kanals fortsetzen; nie vor `currentTime`.
- Neue Videos gehen zuerst auf YouTube. TikTok/Instagram bekommen die Videos, die auf YouTube schon gelaufen
  oder eingeplant sind, in derselben Reihenfolge (jedes Video genau einmal pro Plattform). Buchführung: `schedule_log.json`.

## Ablauf eines Laufs
1. Repo klonen (add_repo qthetaa-oss/Stick-lessons, push), `get_account`, `list_channels`, `list_posts status=scheduled`.
2. Pro Kanal freie Plätze = 10 − geplante Posts. Benötigte neue Videos = freie YouTube-Plätze minus
   noch nicht verwendete fertige Videos (siehe `schedule_log.json` → `unused`).
3. Neue Themen ausdenken (siehe Regeln), Konfigurationen in `engine/compare/videos_<YYYYMMDD>.py` anlegen
   (Vorlage: `videos4.py`, gleiche Helfer `row`, `CAP`, `series`, eigene `if __name__` Kopfzeile kopieren).
4. Rendern: `cd engine/compare && CFG=videos_<datum>.py ./build.sh <name> <seed>` → `out/<name>.mp4` (45 s, mit Musik).
   Vor dem Rendern 3 Standbilder prüfen (`python3 <cfg> <name> still 5 20 40` → `chk_<name>.png` ansehen; `nums` zeigt Endwerte).
5. Fertige Videos nach `videos/auto/<YYYYMMDD>_<name>.mp4` kopieren, commit + push auf `main`
   (Commit-Zeilen: Co-Authored-By: Claude …). URL: `https://raw.githubusercontent.com/qthetaa-oss/Stick-lessons/main/videos/auto/<datei>`.
6. In Buffer einplanen (`create_post`, mode `customScheduled`, schedulingType `automatic`):
   - YouTube: type `short`, categoryId `27`, madeForKids false, Titel ≤ 70 Zeichen mit `#shorts`,
     Beschreibung mit den Zahlen, Kommentar-Frage, Disclaimer („Not financial advice.“ bei Geld), Hashtags inkl. `#shorts`.
   - TikTok/Instagram: kurze Caption, Frage, Disclaimer, Hashtags inkl. `#fyp`.
7. `schedule_log.json` + `TOPICS.md` aktualisieren, commit + push.
8. Dem Inhaber eine kurze Zusammenfassung schicken (SendUserMessage + Videos per SendUserFile, damit er sie auch
   selbst posten kann): neue Themen, Termine je Plattform, Probleme.

## Inhaltsregeln
- Format: Vergleich von 2–3 Figuren über die Zeit („X vs Y vs Z“) – laut Statistik das stärkste Format.
- Gern kontrovers/diskussionswürdig (Leute sollen kommentieren), aber fair und nicht beleidigend; keine Politik,
  keine Religion, keine echten Personen/Marken, keine Gesundheits- oder Glücksspiel-Empfehlungen.
- Mischung: nicht nur Investieren – auch Karriere, Lebensstil, Gewohnheiten, Zeit, Wohnen, Familie, Konsum.
- Jedes Thema nur einmal: vorher `TOPICS.md` prüfen.
- Alle Zahlen mit Python nachrechnen; Captions im Video und im Post müssen exakt zu den Endwerten passen.
- Ende jedes Videos: Frage an die Zuschauer (grün). Disclaimer-Zeilen im Video setzen.
- Erste Key-Zeit muss (15, 24) sein, sonst springt das Intro (Standard-Events animieren bis Sek. 15), oder eigene `events`.

## Wenn etwas schiefgeht
- Buffer-Fehler/Limit: nicht wiederholt neu anlegen; Stand prüfen und dem Inhaber melden.
- Render scheitert: Video weglassen, mit den übrigen weitermachen, im Bericht erwähnen.
- TikTok-Posts mit 0 Aufrufen über mehrere Tage: im Bericht darauf hinweisen (früher Problem bei Buffer-Uploads).
