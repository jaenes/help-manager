# HeLP Manager

Eigene Web-App neben **HeLP Desk** (Lehrkräfte) und der **HeLP App** (Schüler:innen): Lernprofis erfassen, Lernprofi-Ausweise (RFID-Karten) drucken und ausgeben, Blacklist pflegen. Ersetzt die Power App „Lernprofis erfassen“.

- **Live:** https://jaenes.github.io/help-manager/
- **Beta:** https://jaenes.github.io/help-manager/beta/
- **Demo ohne Anmeldung:** Adresse mit `?demo` öffnen (nichts wird gespeichert)

Quelle ist `HeLP-Manager.html`, gebaut mit `python3 werkzeuge/bauen.py [--beta] [--ziel ORDNER]`. Entwickelt wird auf `beta`, live geht `main`; GitHub baut bei jedem Push beide (`.github/workflows/pages.yml`).

## Anmeldung

Gleicher Schlüssel und gleiche App-Registrierung wie HeLP Desk. Der Manager nutzt Anmeldebaustein und Rückkehrseite von HeLP Desk (`/help-editor/anmelden.html`, Beta `/help-editor/beta/anmelden.html`), deshalb muss in Entra **nichts** ergänzt werden. Beide liegen unter `jaenes.github.io`, daher teilen sie Schlüssel und Anmeldung. Ist HeLP Desk im selben Browser schon verbunden und angemeldet, ist es der Manager auch. Gebraucht werden `Sites.ReadWrite.All` (Listen, Dateien) und `User.ReadBasic.All` (Fotos, Namen, Suche), beide sind schon freigegeben.

## Daten

| Was | Wo |
|---|---|
| Lernprofis | Liste **HeLP Lernprofis** (dieselben Spalten wie in der Power App: Titel = UID, Name, Klasse, HeLP Lehrkraft, Status, Bemerkungen, Ausweis gedruckt, BenachrichtigtAm, AusgegebenAm) und neu **Stufe** (Lernprofi | Rookie, leer = Lernprofi) |
| Blacklist | Liste **Blacklist** (Titel, NameBlackList, Begründung) |
| Unterschriften, eigene Fotos | Dokumentbibliothek der HeLP-Seite, Ordner `Lernprofi-Ausweise/Unterschriften` und `…/Fotos` (Dateiname = ID des Lernprofis). Schüler:innen haben auf die Seite keinen Zugriff. |
| Kartenvorlage (Hintergrund, Schullogo, Überschrift, Farbe) | `Lernprofi-Ausweise/Vorlage`, gilt für alle |

Ältere Unterschriften und Bilder aus den Bildspalten der Power App werden angezeigt, soweit Microsoft Graph sie herausgibt. Neue Unterschriften schreibt der Manager nur in die Bibliothek, nicht in die Bildspalte.

## Rookies

Ein **Rookie** ist in HeLP aufgenommen, aber noch kein Lernprofi: kein Ausweis, also kein Druck, kein Einlesen, keine Ausgabe. Gespeichert wird das in der Auswahlspalte **Stufe** der Liste *HeLP Lernprofis*. Der Manager legt sie beim ersten Rookie selbst an (braucht `Sites.Manage.All`, das HeLP Desk für das Punktekonto schon hat). Klappt das nicht, die Spalte von Hand anlegen: Auswahl, Name „Stufe“, Werte „Lernprofi“ und „Rookie“.

- **Anlegen:** beim Neuanlegen *Lernprofi | Rookie* wählen.
- **Aus Team aufnehmen (👥 Aus Team):** ein Team aus Microsoft Teams wählen (Kursteams, in denen ich unterrichte, und Teams, in denen ich Mitglied bin). Die Lernenden werden aufgelistet, Lehrkräfte nicht. Ankreuzen, je Person Lernprofi oder Rookie, gemeinsame Klasse und HeLP-Lehrkraft. Schon Erfasste sind ausgegraut, Blacklist-Treffer werden markiert und nur nach Bestätigung aufgenommen.
- **Befördern:** im Rookie *⬆ Zum Lernprofi machen*, oder mehrere Rookies ankreuzen → *Zu Lernprofis*. Filter *Rookies* zeigt alle; am Eintrag steht, seit wann jemand Rookie ist. Ein Lernprofi ohne Ausweis lässt sich wieder zum Rookie zurückstufen.
- HeLP Desk zeigt Rookies in den Lernprofis mit dem Aufkleber „Rookie“.

## Team „HeLP Lernprofis“ (Zugang zur HeLP App)

Wer im Team **HeLP Lernprofis** (Microsoft-365-Gruppe) ist, hat Zugang zur HeLP App. Neue Lernprofis nimmt der Power-Automate-Flow auf, sobald der Ausweis abholbereit ist. Für den **Bestand** gibt es im Lernprofi oben den Schalter **Im Team „HeLP Lernprofis“**: an = im Team, einschalten nimmt auf, ausschalten nimmt (nach Rückfrage) heraus. Der Filter **Nicht im Team** zeigt alle, die noch fehlen.

- Braucht die Berechtigung `GroupMember.ReadWrite.All` (delegiert, **Zustimmung durch die Administration** in Entra) und dass man selbst Mitglied, zum Aufnehmen am besten Besitzer:in des Teams ist.
- Der Teamstatus wird nach dem Laden still geholt. Fehlt die Zustimmung noch, steht im Lernprofi ein Knopf zum Prüfen, der die Anmeldung mit der neuen Berechtigung anstößt.

## Ablauf eines Ausweises

1. **Zu drucken:** Lernprofi anlegen, Unterschrift leisten lassen, ggf. Foto (sonst das Office-365-Foto).
2. **Drucken:** in die Druckliste (einzeln oder viele angekreuzt) → *Drucken*. Danach fragt der Manager, ob alles gedruckt ist, und setzt *Ausweis gedruckt*.
3. **Einlesen:** im Lernprofi auf *📶 Einlesen*, Karte an den Leser halten; Enter speichert die UID (doppelte UIDs werden abgewiesen). Damit ist der Ausweis **abholbereit**.
4. **Benachrichtigen** übernimmt wie bisher der Power-Automate-Flow (Team „HeLP Lernprofis“, Nachricht in Teams, `BenachrichtigtAm`).
5. **Ausgeben:** Reiter *Ausgabe*, Karte an den Leser, Enter → `AusgegebenAm`. Unbekannte Karten lassen sich dort direkt einem Lernprofi zuordnen.

*Ersatzausweis* setzt UID, gedruckt, BenachrichtigtAm und AusgegebenAm zurück (wie in der Power App).

## Kartendrucker Matica MC310

Gedruckt wird direkt aus dem Browser, ohne PDF: jede Karte ist eine Seite im Format CR80 (85,6 × 54 mm). Im Druckfenster von Chrome oder Edge:

- Drucker **Matica MC310**
- Papierformat **CR80**, Ausrichtung quer
- Ränder **Keine**, Skalierung **Standard**
- **Hintergrundgrafiken** an

Mehrere Karten gehen als ein Druckauftrag an den Drucker. Für Probedrucke gibt es *A4-Bogen* (10 Karten je Seite mit Schnittlinien).
