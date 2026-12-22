# Co kde je? — domácí archiv

Webová databáze uschovaných věcí v domácnosti. Kdokoli z rodiny s odkazem může
věci hledat, přidávat, upravovat i mazat přímo ve stránce (tlačítko **+ Přidat**,
klepnutí na věc = úprava). Na telefonu jde stránka přidat na plochu jako aplikace
(Safari → Sdílet → Přidat na plochu; Chrome → ⋮ → Přidat na plochu).

## Jak to funguje

```
stránka (GitHub Pages, site/)  ──GET/POST──▶  Apps Script (apps_script/Code.gs)  ──▶  Google Tabulka
```

- **Data** jsou v Google Tabulce **„Co kde je – data“** (Drive tomas.dinkov@gmail.com),
  první list, sloupce `id | nazev | misto | detail | stitky | upraveno`.
  Hromadné úpravy jdou dělat přímo v tabulce — řádek bez `id` dostane id sám.
  Smazané věci se přesouvají na list `smazane`; tabulka má i historii verzí.
- **API** je Apps Script vázaný na tabulku, nasazený jako webová aplikace
  (Spustit jako: já, Přístup: Kdokoli). Jeho URL je v `site/index.html` (`var API`).
- **Stránka** je statická (`site/`), GitHub Actions ji při pushi nasadí na Pages.
  Poslední načtený seznam si drží v `localStorage`, takže se ukáže i offline.
- Přístup = kdo má odkaz, smí měnit. Stránka má `noindex`, URL je neuhádnutelná.

## Úprava API

Po změně `apps_script/Code.gs`: v tabulce Rozšíření → Apps Script → vložit kód →
**Nasadit → Spravovat nasazení → ✎ → Verze: Nová verze → Nasadit**. Tak zůstane
stejná URL (nové nasazení by URL změnilo).

## Lokálně

Stačí otevřít `site/index.html` přes libovolný statický server
(`python3 -m http.server -d site`).
