# Co kde je? — domácí archiv

Webová databáze uschovaných věcí v domácnosti. Z jednoduchého textového souboru
[data.txt](data.txt) se generuje hledatelná stránka (vyhledávání bez ohledu na
diakritiku, filtr podle místa, počty krabic). GitHub Actions po každé úpravě
přegeneruje a publikuje na GitHub Pages. Stránka má `noindex` (nedohledatelná přes Google).

## Přidání / úprava věci

Uprav [data.txt](data.txt) (přímo na GitHubu — tlačítko ✎ ve footeru stránky, nebo
zde) a ulož (commit). Stránka se sama přegeneruje do ~minuty.

Formát řádku:

```
Název | Místo | Detail (kde přesně) | Štítky
```

- **Místo**, **Detail** i **Štítky** jsou volitelné.
- Štítků může být víc oddělených čárkou (např. `Antoine, kemp`).
- Když je v Detailu „N krabic", zobrazí se odznak počtu.
- Řádky začínající `#` jsou poznámky.

Příklad:

```
Stan | Půda | sektor 5, modrá krabice | kemp
Lékárnička | Koupelna | horní skříňka
```

## Lokálně

```sh
python3 co_kde.py --out out.html   # bez závislostí (jen standardní knihovna)
```
