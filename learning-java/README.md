# learning-java

Java tanulási jegyzetek és gyakorló projektek: a nyelvi alapoktól a Selenium/REST Assured tesztautomatizáláson át a Spring Boot integrációs tesztekig.

## Tartalom

| Mappa | Leírás | Java | Build |
|---|---|---|---|
| [java-programozas-1-3](java-programozas-1-3/) | Nyelvi alapok: operátorok, ciklusok, elágazások, enum (17 feladat) | bármely JDK | `javac` |
| [java-24-ora](java-24-ora/) | „Java 24 óra alatt” könyv példái: tömbök, osztályok, öröklődés, Swing (21 feladat) | bármely JDK | `javac` |
| [java-reprogramozas](java-reprogramozas/) | Videós tananyag: OOP, generikusok, kollekciók, lambdák, streamek, I/O, szálak | 21 | `javac` |
| [test-automation/selenium-learning](test-automation/selenium-learning/) | 17 egymásra épülő szint: JUnit, Selenium, POM, REST Assured, WireMock, párhuzamos futtatás | 21 | Maven |
| [test-automation/orangehrm-lepesrol-lepesre](test-automation/orangehrm-lepesrol-lepesre/) | OrangeHRM UI tesztautomatizálás 10 lépésben, Docker és GitHub Actions támogatással | 21 | Maven |
| [test-automation/demo](test-automation/demo/) | Minimális Maven quickstart Selenium bejelentkezési teszttel | 21 | Maven Wrapper |
| [automata-tester/spring-wiremock-demo](automata-tester/spring-wiremock-demo/) | Spring Boot 3 REST API, Testcontainers és WireMock integrációs tesztek | 21 | Maven |
| [automata-tester/junior-java-backend](automata-tester/junior-java-backend/) | Junior Java Backend tanfolyam 7 leckéje: alapok, OOP, kivételek, interfészek, kollekciók, Swing, JDBC, HTTP, XML/JSON (64 feladat) | 21 | `javac` / Maven |
| [automata-tester/feladatlapok](automata-tester/feladatlapok/) | Bankszámla TDD lépésenként, újság-nyilvántartó dolgozat, Mockito lánc | 21 | Maven |
| [test-automation/webshop-tesztautomatizalas](test-automation/webshop-tesztautomatizalas/) | ISTQB tesztautomatizálás 10 lépésben: TDD, Spring Boot REST API, REST Assured, séma- és contract teszt, WireMock, adat- és kulcsszóvezérelt tesztek, TAF-rétegek, CI | 21 | Maven |
| [automata-tester/orangehrm-ui-test-automation](automata-tester/orangehrm-ui-test-automation/) | Vizsgaremek: az OrangeHRM demo UI tesztjei Page Object Model mintával, Docker támogatással | 17 | Maven Wrapper |
| [automata-tester/api-motor-teszteles](automata-tester/api-motor-teszteles/) | Az API-MOTOR REST API tesztjei (JUnit, REST Assured); a tesztelt API-t a mellékelt `api-motor.jar`-ból külön kell elindítani | 17 | Maven |
| [automata-tester/pom](automata-tester/pom/) | A `selenium-learning`, az `orangehrm-lepesrol-lepesre` és a `demo` anyag másik változata, eltérő verziókkal | 17 (`demo`: 27) | Maven |
| [automata-tester/ujsag-nyilvantarto](automata-tester/ujsag-nyilvantarto/) | Konzolos program: újságok adatainak beolvasása CSV-ből, öröklődés, validált setterek, szűrés és összesítés | bármely JDK | `javac` |
| [automata-tester/tesztelo-kviz](automata-tester/tesztelo-kviz/) | Böngészőben futó gyakorló és vizsga kvíz a junior automata tesztelő tananyaghoz (HTML, CSS, JavaScript) | – | – |
| [automata-tester/number-guessing-game](automata-tester/number-guessing-game/) | Böngészőben futó számkitalálós játék 1 és 100 között (HTML, CSS, JavaScript) | – | – |
| [automata-tester/favorite-movie-landing](automata-tester/favorite-movie-landing/) | Statikus filmbemutató oldal (HTML, CSS) | – | – |
| [automata-tester/docs](automata-tester/docs/00-index.md) | Kézikönyv a tesztprojektekben használt API-khoz (JUnit, Selenium, REST Assured, Hamcrest, Jackson, WireMock) | – | – |

## Egységes felépítés

- **Elnevezés:** minden mappa kebab-case, a sorrendet kétjegyű előtag adja (`01-hello-world`, `03-fejezet/07-modem`, `05-listazas`).
- Minden feladat / projekt saját `README.md`-vel rendelkezik: mit mutat be, milyen fájlokból áll, hogyan futtatható.
- A build nélküli feladatok szerkezete: `<feladat>/src/*.java`, fordítás `javac -d out src/*.java` paranccsal.
- A Maven projektek önállóan futtathatók a saját mappájukból: `mvn clean test` (vagy `./mvnw clean test`, ahol van wrapper).
- A szöveges fájlok UTF-8 kódolásúak, LF sorvégzéssel (lásd [.gitattributes](.gitattributes)); a build kimenetek (`target/`, `out/`) nincsenek verziókezelve.

## Egységes verziók

A Maven projektek többsége Java 21-re fordít (`maven.compiler.release`, a Spring Boot projekteknél `java.version`), és az alábbi verziókat használja. Az eltérő projektek a táblázat alatt szerepelnek.

| Függőség / eszköz | Verzió | Hol |
|---|---|---|
| JUnit (BOM) | 6.1.3 | `selenium-learning`, `orangehrm-lepesrol-lepesre`, `demo`, `webshop` 01–02, `feladatlapok`, `junior-java-backend` 07 |
| Selenium | 4.54.0 | `test-automation` |
| WebDriverManager | 6.4.0 | `test-automation` |
| REST Assured | 6.3.0 | `selenium-learning` |
| Jackson | 2.23.0 | `selenium-learning` |
| WireMock (standalone) | 3.13.2 | `selenium-learning`, `webshop` 06–10, `spring-wiremock-demo` 03 |
| maven-compiler-plugin / maven-surefire-plugin | 3.16.0 / 3.6.1 | `selenium-learning`, `orangehrm-lepesrol-lepesre`, `demo`, `webshop` 01–02, `feladatlapok`, `junior-java-backend` 07 |
| Maven Wrapper disztribúció | 3.10.2 | `demo`, `orangehrm …/10-docker-ci-wrapper` |
| Spring Boot | 3.5.16 | `spring-wiremock-demo`, `webshop` 03–10 |

A táblázatban a `selenium-learning`, az `orangehrm-lepesrol-lepesre` és a `demo` a `test-automation` mappában lévő változatot jelenti.

A `spring-wiremock-demo` és a `webshop` 03–10 moduljaiban a JUnit és a REST Assured, az előbbiben a Testcontainers verzióját is a Spring Boot BOM adja (Spring Boot 3.x-hez JUnit 5 tartozik), ezért ott nincs kézzel rögzítve.

Eltérő verziókat használó projektek az `automata-tester` mappában:

| Projekt | Java | JUnit | Selenium | WebDriverManager | REST Assured | Jackson | WireMock |
|---|---|---|---|---|---|---|---|
| `orangehrm-ui-test-automation`, `pom/orangehrm-lepesrol-lepesre` | 17 | 5.10.2 | 4.18.1 | 5.7.0 | – | – | – |
| `pom/java17-selenium-learning` | 17 | 5.11.4 | 4.27.0 | – | 5.5.0 | 2.18.2 | 3.10.0 |
| `api-motor-teszteles` | 17 | 5.12.2 | – | – | 5.5.1 | – | – |
| `pom/demo` | 27 | 6.1.3 | 4.52.0 | 6.4.0 | – | – | – |

Verzióemeléskor a fenti táblázatokat és az érintett `pom.xml`-ek `<properties>` blokkját együtt kell frissíteni.

## Előfeltételek

- JDK 21 vagy újabb; az `automata-tester/pom/demo` projekthez JDK 27 vagy újabb
- Maven 3.9+
- Google Chrome a Selenium tesztekhez
- Docker a `spring-wiremock-demo` Testcontainers alapú tesztjeihez

## Licenc

[MIT](LICENSE)
