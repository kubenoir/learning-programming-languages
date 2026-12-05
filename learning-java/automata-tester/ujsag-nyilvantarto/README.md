# ujsag-nyilvantarto

| Feladat száma     | Feladat rövid leírása | Ajánlott Feature Branch neve               |
|:------------------| :--- |:-------------------------------------------|
| **Feladat I.**    | Osztályhierarchia kialakítása, ÁFA számítás és véglegesített heti kalkuláció | `feature/newspaper-domain-model`                |
| **Feladat II.**   | CSV fájl beolvasása és natív tömbben való tárolása | `feature/csv-array-storage`                |
| **Feladat III.**  | Validált setterek és hibadobások (kivételkezelés) | `feature/data-validation-and-exceptions`               |
| **Feladat IV.**   | Hetilapok szűrt listázása az összes adattal | `feature/list-weekly-magazines`            |
| **Feladat V.**    | Legalább 6-szor megjelenő napilapok szűrése | `feature/filter-frequent-dailies`          |
| **Feladat VI.**   | Általános újságok darabszámának összesítése | `feature/count-general-magazines`          |
| **Feladat VII.**  | Legdrágább sajtótermék megkeresése és kiírása | `feature/find-most-expensive-paper`  |
| **Feladat VIII.** | A legelsőként beolvasott napilap megkeresése | `feature/find-first-daily-newspaper` |

## Git Workflow és Kiadási Információk

A fejlesztés során alkalmazott ágstruktúra és a végtermék elhelyezkedése:

1. **Fejlesztés (`feature/*`):** Az egyes feladatok megoldásai különálló feature ágakon találhatóak a GitHubon (a `develop` és a `main` ágak mellett).
2. **Integráció (`develop`):** Az összes részfeladat végleges, tesztelt és működő verziója a `develop` ágon lett összefésülve.
3. **Kiadás (`master`):** A `develop` ág véglegesített állapotáról egy hivatalos kiadás (Release) készült a `master` ágra, amely verziócímkével (`Tag`) van megjelölve a végleges állapot rögzítéséhez.
