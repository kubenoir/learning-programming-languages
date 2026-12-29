# Tesztek futtatása — automatizált mód (GitHub Actions)

Ebben a repóban a `.github/workflows/maven-tests.yml` workflow nem fut le, mert a GitHub csak a
repó gyökerében lévő `.github/workflows/` mappát olvassa.

Ha a projekt önálló repó (ez a mappa a repó gyökere), a workflow a következő eseményekre indul:

- `push` a `main`, `develop`, `feature/**`, `release/**` és `hotfix/**` ágakra, valamint a
  `v*.*.*` tagekre
- `pull_request` a `main` és `develop` ágra
- kézzel (**Actions → maven tests → Run workflow**, `workflow_dispatch`)

Lépései:

1. Kódletöltés (`actions/checkout`)
2. JDK 17 (Temurin) beállítása Maven cache-sel
3. A `mvnw` futtatási jogosultságának beállítása
4. `./mvnw clean test` futtatása headless módban (a `GITHUB_ACTIONS` változó miatt a
   `BaseTest` automatikusan headless Chrome-ot indít)
5. A `target/surefire-reports/` mappa feltöltése `surefire-reports` néven artifactként,
   a tesztek eredményétől függetlenül (`if: always()`)

---
[⬅ Vissza a tartalomjegyzékhez](../README.md)
