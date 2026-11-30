# Lauf-Adventskalender – Einrichtung (ca. 15 Minuten)

Jane und Anna brauchen kein Konto. Du richtest einmal zwei kostenlose Dinge ein:
eine kleine Online-Datenbank (Firebase), damit beide die Einträge der anderen sehen,
und eine Adresse im Netz (GitHub Pages), unter der die App läuft.

## 1. Datenbank anlegen (Firebase, kostenlos)

1. Auf https://console.firebase.google.com mit einem Google-Konto anmelden.
2. **Projekt hinzufügen**, Name z. B. `lauf-advent`. Google Analytics kannst du ausschalten.
3. Links **Build → Firestore Database → Datenbank erstellen**.
   - Standort: `europe-west3 (Frankfurt)`
   - Modus: **Produktionsmodus**
4. Oben den Reiter **Regeln** öffnen, alles löschen, den Inhalt von `firestore.rules` einfügen und **Veröffentlichen**.
5. Zahnrad oben links → **Projekteinstellungen** → unten bei „Meine Apps“ auf **</>** (Web) klicken,
   einen Namen eingeben (Hosting *nicht* ankreuzen) und **App registrieren**.
6. Es erscheint ein Block `const firebaseConfig = { apiKey: ..., ... }`.
   Kopiere den Teil in den geschweiften Klammern und ersetze damit in `config.js` das `null` hinter `firebase:`.
   Das sieht dann so aus:

   ```js
   firebase: {
     apiKey: "AIza…",
     authDomain: "lauf-advent.firebaseapp.com",
     projectId: "lauf-advent",
     storageBucket: "lauf-advent.appspot.com",
     messagingSenderId: "…",
     appId: "…"
   }
   ```


## 2. Online stellen (GitHub Pages, kostenlos)

1. Auf GitHub ein neues **öffentliches** Repository anlegen, z. B. `laufkalender`.
2. **Add file → Upload files**: den gesamten Inhalt dieses Ordners hochladen
   (`index.html`, `config.js`, `manifest.webmanifest`, `sw.js`, Ordner `icons`). Commit.
3. **Settings → Pages → Branch: `main`, Ordner `/ (root)` → Save.**
4. Nach 1–2 Minuten ist die App erreichbar unter
   `https://DEIN-NAME.github.io/laufkalender/`

Alternative ohne GitHub: auf https://app.netlify.com/drop den Ordner per Drag & Drop hochladen.

## 3. Links verschicken

Die geheime Kennung der Challenge steht **nur im Link** (`?c=…`), nicht im Repository:

- Jane: `https://DEIN-NAME.github.io/laufkalender/?c=GEHEIME-KENNUNG#jane`
- Anna: `https://DEIN-NAME.github.io/laufkalender/?c=GEHEIME-KENNUNG#anna`

Als Kennung eine zufällige Zeichenfolge aus 20–64 Buchstaben, Ziffern, `-` oder `_` verwenden.

Beim ersten Öffnen über das Home-Bildschirm-Icon fragt die App einmal „Wer bist du?“ und merkt es sich danach.

## 4. Auf den Home-Bildschirm

- **iPhone (Safari):** Link öffnen → Teilen-Symbol (Quadrat mit Pfeil) → **Zum Home-Bildschirm** → Hinzufügen.
- **Android (Chrome):** Link öffnen → ⋮ oben rechts → **Zum Startbildschirm hinzufügen** bzw. **App installieren**.

Dann erscheint das Icon (Laufschuh mit Weihnachtsmütze) und die App öffnet sich im Vollbild wie eine richtige App.

## Gut zu wissen

- Wer den kompletten Link kennt, kann eintragen. Die Kennung steht nur im Link, nicht im öffentlichen Repository –
  den Link also nicht öffentlich posten.
- Firebase bleibt bei dieser Nutzung weit im kostenlosen Rahmen.
- Solange in `config.js` noch `firebase: null` steht, läuft die App im **Demo-Modus**:
  Einträge bleiben dann nur auf dem jeweiligen Gerät.
