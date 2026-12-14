# Website-Zinsen (arfinanz.de/finanzierung.html)

`rates.json` wird jeden Montag vom Task „Wöchentliches Zinsupdate“ (07:50) aktualisiert – Pflicht, ohne Ausnahme.
Um 10:38 prüft der Task „Zins-Kontrolle Website (Montag)“, ob `updated` = heute ist, und trägt den Zins sonst selbst nach.
Die Netlify-Funktion `/api/rates` auf arfinanz.de liest diese Datei.

- `mortgage10y` = Wochenzins 10 Jahre bei 100 %-Finanzierung (exakt, zwei Nachkommastellen, nicht gerundet).
  Die Website zeigt diesen Wert als Mitte (Volksbank) und daneben Sparda −0,17 und Sparkasse +0,26.
- `updated` = Datum (JJJJ-MM-TT). Der Zins wird NIE ausgeblendet: die Website zeigt immer den letzten Wert aus dieser Datei (ist er älter als 10 Tage, ändert sich nur die Beschriftung von „this week's rates“ auf „rates for <Monat>“).
- Nur diese Felder ändern, Dateiname und Ort nicht ändern.
