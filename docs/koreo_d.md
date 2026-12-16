# Koreó D – Motion Graph-súlyozás (2026-12-16)

**Kapcsoló mögött, az alap továbbra is az A motor.** Bekapcsolás: telefon → Fejlesztői eszközök → Koreográfia-motor → **D**; stúdióban (`?editor`) a Motor-választó „Koreó D (átmenet-gráf)” (csak az automatikus javaslatot építi újra, a játékot nem).

## Mit csinál
- Ugyanaz, mint az A motor, egy különbséggel: a mozdulatválasztás (`pickFrom`) súlyát megszorozza azzal, mennyire illik a jelölt az **előtte álló** mozdulathoz (refrén, versszak, felvezetés, híd sorrendje szerint).
- Szorzó (percentilis-sávok, `docs/motion_graph_report.md`): ≥56 → 1,30 · ≥49 → 1,15 · ≥38 → 1,00 · ≥30 → 0,75 · ≥16 → 0,40 · alatta 0,10; ismeretlen pár (tanult, tervezett, ikon-mozdulat) → 1,00. Nem a legjobbat választja, csak súlyoz → a változatosság megmarad.
- Felépítésnél (Junior/Haladó/Senior) a legegyszerűbb mozdulat marad elöl, a többi sorrendje az átmenet szerint.
- Kisgyereknél és a Dance Central-módban ki van kapcsolva. A B/C motor módosításait (fej-simítás, dalszerkezet, nyelvtan) a D **nem** örökli (`koreoUj()` csak b/c).
- A gráf (≈610 kB) csak D esetén töltődik le; játék közben semmit nem számol. Ha nem töltődik be → A motor (terv-kulcs `t6`); ha a D építése hibát dob → A motor, és ez a terv nem zárolódik. D-terv kulcsa: `t8d_g1`.

## Mérés (6 dalprofil × 2 mag, gép)
| | A | D |
|---|---|---|
| átmenet-pontszám átlag (összes szint) | 51,4 | 52,6 |
| Haladó: átlag / gyenge (<40) / jó (≥56) | 47,9 / 20% / 20% | 50,6 / 13% / 31% |
| Profi: átlag / gyenge / jó | 49,7 / 9% / 24% | 50,8 / 8% / 29% |
| Haladó lejátszás: póz-ugrás a váltásnál (bnd / bnd90) | 3,35 / 6,23 | 3,13 / 5,81 |
| Haladó: sebesség-tüske / rángás / forgás a váltásnál | 1,20 / 3,26 / 2,01 | 1,23 / 3,34 / 2,19 |
| változatosság (egyedi mozdulat-arány) | 0,537 | 0,535 |
| koreó-építés ideje (Haladó, 180 mp, laptop) | 5–12 ms | 4,5–9 ms |

Kisgyerek és Junior: változatlan (kisgyereknél szándékosan ki; juniornál ugyanaz a koreó jött ki). A javulás mérsékelt és vegyes (a póz-ugrás csökken, a forgás-mutató kicsit nő) – **a döntés Zori TV-s A/B összevetése.**
