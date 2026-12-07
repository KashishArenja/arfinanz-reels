# Website-Zinsen (arfinanz.de/finanzierung.html)

`rates.json` wird jeden Montag vom Task „Wöchentliches Zinsupdate“ aktualisiert.
Die Netlify-Funktion `/api/rates` auf arfinanz.de liest diese Datei.

- `mortgage10y` = Wochenzins 10 Jahre bei 100 %-Finanzierung (Sollzins), auf 0,1 gerundet.
  Die Website zeigt diesen Wert als Mitte und daneben −0,2 und +0,2.
- `updated` = Datum (JJJJ-MM-TT). Ist es älter als 21 Tage, nimmt die Website automatisch den Bundesbank-Monatswert.
- Nur diese Felder ändern, Dateiname und Ort nicht ändern.
