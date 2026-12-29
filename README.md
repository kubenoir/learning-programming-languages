# learning-programming-languages

Programozási nyelvek tanulásához készült gyakorlófeladatok és kis projektek gyűjteménye, nyelvenként külön mappában. Azoknak szól, akik példákon keresztül tanulnak; a kód tanulási célú, nem éles használatra készült.

## Tartalom

| Mappa | Nyelv, téma | Mi van benne? |
|---|---|---|
| [learning-ai](learning-ai/) | Python, gépi tanulás | Képfelismerő modell 15 lépésben és egy kis magyar nyelvi modell 8 lépésben, a nulláról felépítve |
| [learning-java](learning-java/) | Java | Nyelvi alapok, OOP, tesztautomatizálás (JUnit, Selenium, REST Assured, WireMock), Spring Boot |
| [learning-python](learning-python/) | Python | Alapok, haladóbb nyelvi elemek, grafikus felületek (tkinter, Kivy), két játék |
| [learning-go](learning-go/) | Go | Nyelvi alapok és tesztvezérelt (TDD) feladatok |
| [learning-groovy](learning-groovy/) | Groovy | Rövid szkriptek a nyelv alapjaihoz |
| [learning-perl5](learning-perl5/) | Perl 5 | Alapok, fájlkezelés, reguláris kifejezések, modulok, adatbázis-kezelés |
| [learining-nodejs](learining-nodejs/) | JavaScript, Node.js | HTTP-szerver, saját modul, Socket.IO, események, Express |
| [learning-react](learning-react/) | JavaScript, React | Kis React-alkalmazások és egy WebSocket-alapú csevegőszerver |

### learning-ai

- **Képfelismerő modell (01–15. lépés):** a NumPy-ban kézzel írt lineáris regressziótól a PyTorch-modellen, a kiértékelésen és az ONNX-exporton át a HTTP-szolgáltatásig és a böngészős demóig. A modell babnövények leveleiről ismeri fel a betegségeket. A [11-projekt](learning-ai/11-projekt/) ugyanezt telepíthető, tesztelt Python-csomagként valósítja meg.
- **[Nyelvi modell](learning-ai/nyelvi-modell/) (01–08. lépés):** tanítóadat, bigram, tokenizáló, figyelem, előtanítás, szöveggenerálás, kiértékelés, utótanítás.

A lépések listája és a telepítés a [learning-ai README-jében](learning-ai/README.md) van.

### learning-java

- **Nyelvi alapok:** [java-programozas-1-3](learning-java/java-programozas-1-3/), [java-24-ora](learning-java/java-24-ora/) és [java-reprogramozas](learning-java/java-reprogramozas/).
- **Tesztautomatizálás ([test-automation](learning-java/test-automation/)):**
  - [selenium-learning](learning-java/test-automation/selenium-learning/): JUnit, Selenium és API-tesztek 17 szinten
  - [orangehrm-lepesrol-lepesre](learning-java/test-automation/orangehrm-lepesrol-lepesre/): egy webalkalmazás felületi tesztjei 10 lépésben
  - [webshop-tesztautomatizalas](learning-java/test-automation/webshop-tesztautomatizalas/): Spring Boot REST API és tesztjei 10 lépésben
  - [demo](learning-java/test-automation/demo/): minimális Maven-projekt Selenium bejelentkezési teszttel
- **Tanfolyami anyagok és önálló projektek ([automata-tester](learning-java/automata-tester/)):**
  - [junior-java-backend](learning-java/automata-tester/junior-java-backend/): 7 lecke az alapoktól a JDBC-ig, valamint az XML- és JSON-kezelésig
  - [feladatlapok](learning-java/automata-tester/feladatlapok/): bankszámla TDD-vel, újságos dolgozat, Mockito
  - [spring-wiremock-demo](learning-java/automata-tester/spring-wiremock-demo/): Spring Boot API integrációs tesztekkel (Testcontainers, WireMock)
  - [orangehrm-ui-test-automation](learning-java/automata-tester/orangehrm-ui-test-automation/): Selenium-vizsgaprojekt
  - [api-motor-teszteles](learning-java/automata-tester/api-motor-teszteles/): REST API tesztjei; a tesztelt API csak lefordítva (`api-motor.jar`), forráskód nélkül van mellékelve
  - [ujsag-nyilvantarto](learning-java/automata-tester/ujsag-nyilvantarto/): Java-program újságok adatainak CSV-ből való feldolgozására
  - [tesztelo-kviz](learning-java/automata-tester/tesztelo-kviz/), [number-guessing-game](learning-java/automata-tester/number-guessing-game/) és [favorite-movie-landing](learning-java/automata-tester/favorite-movie-landing/): böngészőben futó kvíz, számkitalálós játék és filmbemutató oldal
  - [pom](learning-java/automata-tester/pom/): a Selenium-, az OrangeHRM- és a demo-anyag egy másik változata
  - [docs](learning-java/automata-tester/docs/00-index.md): kézikönyv a tesztekben használt könyvtárakhoz

### A többi mappa

- **learning-python:** [junior](learning-python/junior/) (alapok a kivételkezelésig, modulokig és hálózati programozásig), [medior](learning-python/medior/) (lambda, closure, dekorátor), [gui](learning-python/gui/) (tkinter és Kivy), [games](learning-python/games/) (ágyús játék és Ping).
- **learning-go:** [base](learning-go/base/) (egyfájlos példák) és [tdd](learning-go/tdd/) (23 kis modul tesztekkel, a „Hello, world”-től a mockolásig, a párhuzamosságig és a `select` utasításig).
- **learning-groovy:** [base](learning-groovy/base/) (változók, listák, függvények, closure-ök, osztályok, fájlkezelés, kivételek).
- **learning-perl5:** nyolc témamappa a [1.hello_world](learning-perl5/1.hello_world/) mappától a [8.db_operation](learning-perl5/8.db_operation/) mappáig.
- **learining-nodejs:** nyolc példa a [base](learining-nodejs/base/) mappában; az utolsó kettő Express-alkalmazás.
- **learning-react:**
  - [hello-world](learning-react/hello-world/): könyvlista osztálykomponensekkel
  - [starwars](learning-react/starwars/): szereplőválasztó
  - [hook](learning-react/hook/): `useState` és `useEffect`
  - [posts](learning-react/posts/): bejegyzések lekérése egy API-ból, `useReducer`
  - [chat](learning-react/chat/): a Create React App kiinduló sablonja
  - [live-chat](learning-react/live-chat/): csevegőszerver Node.js-ben, WebSockettel

## Használat

A nyelvi mappák egymástól függetlenek. Ahol a feladatnak saját README-je van, azt kövesd. A `learning-ai` lépései egymásra épülnek, ezért azokat sorban futtasd.

| Mappa | Mi kell hozzá? | Futtatás |
|---|---|---|
| `learning-ai` | Python 3.14 | a [README](learning-ai/README.md) telepítési lépései szerint |
| `learning-java` | JDK 21 és Maven 3.9+ a legtöbb projekthez; a Selenium-tesztekhez Google Chrome, egyes projektekhez Docker; az `automata-tester/pom/demo` Java 27-re fordít | a Maven-projektek többségénél a projekt mappájából: `mvn clean test`; ahol a feladat README-je mást ír, az az irányadó |
| `learning-go/tdd` | Go; a szükséges verzió a modul `go.mod` fájljában van | a modul mappájából: `go test -v` |
| `learining-nodejs` Express-példái | Node.js és npm | a `myapp` mappából: `npm install`, majd `npm start` |
| `learning-react`, a `live-chat` kivételével | Node.js és npm | az alkalmazás mappájából: `npm install`, majd `npm start` |

A Node.js- és React-példák régebbi csomagverziókat használnak (például React 16, Express 4.16), ezért új Node.js-verzióval nem biztos, hogy módosítás nélkül elindulnak.

## CI

A [learning-ai.yml](.github/workflows/learning-ai.yml) GitHub Actions-folyamat csak a `learning-ai/11-projekt` mappát ellenőrzi: kódstílus (`ruff`) és tesztek (`pytest`). Push és pull request esetén fut, ha ez a mappa vagy maga a folyamat fájlja változik. A többi mappának nincs automatikus ellenőrzése.

## Licenc

A repó [MIT-licencű](LICENSE). A benne lévő külső összetevőkre a saját licencük érvényes, például:

- Font Awesome Free: [LICENSE.txt](learining-nodejs/base/8.express_routing/myapp/public/vendor/fontawesome-free/LICENSE.txt)
- Montserrat betűkészlet: [OFL.txt](learning-python/gui/kivy/3.configuracio/fonts/OFL.txt)
- Ping játék: GPL, a [ping.py](learning-python/games/ping/ping.py) fejléce szerint
