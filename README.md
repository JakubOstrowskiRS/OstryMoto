# OstryMoto

Aplikacja kanału motocyklowego. Strona główna zostaje wizytówką, a dziennik tras jest osobną stroną dynamiczną. Dane wyjazdów i wiadomości z formularza są w bazie SQLite i przechodzą przez API REST.

## Jak uruchomić

Potrzebny jest Python 3.11 lub nowszy. W folderze projektu uruchom:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements-dev.txt
Copy-Item .env.example .env
.\.venv\Scripts\python.exe run.py
```

Na Windows można też kliknąć dwukrotnie `start.bat`. Skrypt sam utworzy środowisko, skopiuje `.env` i uruchomi serwer.

Potem otwórz w przeglądarce:

- strona główna: http://127.0.0.1:8080/
- dziennik tras: http://127.0.0.1:8080/trasy
- dokumentacja API: http://127.0.0.1:8080/dokumentacja

Kod edycji na stronie `/trasy` to wartość `ADMIN_TOKEN` z pliku `.env`. Po skopiowaniu `.env.example` jest to `zmien-ten-kod`.

Serwer zatrzymuje się skrótem `Ctrl+C`.

Testy:

```powershell
.\.venv\Scripts\python.exe -m pytest
```

Wersja produkcyjna: w `.env` ustaw `FLASK_ENV=production` oraz własne `SECRET_KEY` i `ADMIN_TOKEN`, potem ponownie `run.py`.

## Co poprawiono po odmowie

Oddana wcześniej wersja była statyczną stroną. Ta wersja ma serwer, bazę i testy.

| Zarzut | Gdzie to jest teraz |
| --- | --- |
| Brak frameworka z warstwą serwerową | Flask, kategoria A |
| jQuery nie jest frameworkiem testowym | pytest, kategoria C |
| Brak API REST, CRUD i bazy | `/api/rides`, SQLite, operacje GET, POST, PUT, DELETE |
| Jedna strona, brak strony dynamicznej | `/trasy` pobiera dane z API |
| Brak formularza z walidacją i integracji z API | formularz wyjazdu i formularz kontaktu |
| Brak testów, `.env`, audytu i wersji produkcyjnej | pytest, `.env.example`, `pip-audit`, Waitress |

## Podział na części projektu

| Część | Punkty | Co jest w projekcie |
| --- | --- | --- |
| 1. Aplikacja i API REST | 25 | Flask, SQLite, endpointy CRUD dla tras, zapis formularza kontaktu |
| 2. Interfejs z frameworkiem UI | 30 | Bootstrap: nawigacja, siatka galerii i tras, formularze, modale, widok mobilny |
| 3. Testy, bezpieczeństwo i uruchomienie | 25 | pytest, `.env`, audyt zależności, nagłówki HTTP, kod edycji, start produkcyjny |

## Frameworki z trzech kategorii

| Kategoria | Framework | Wersja | Rola w projekcie |
| --- | --- | --- | --- |
| A — aplikacja z warstwą serwerową | Flask | 3.1.3 | Serwer, API REST, CRUD, baza SQLite |
| B — interfejs | Bootstrap | 5.3.3 | Menu, formularze, okna modalne |
| C — testy | pytest | 9.2.0 | Testy automatyczne API i strony `/trasy` |

Vue 3 pobiera i zapisuje trasy przez API. jQuery obsługuje linki z `config.js` i wysyłkę formularza kontaktu. Żaden z nich nie zastępuje kategorii A, B ani C.

## Wersja produkcyjna

W `.env` ustaw `FLASK_ENV=production` oraz własne `SECRET_KEY` i `ADMIN_TOKEN`, potem uruchom ponownie `run.py`. W tym trybie aplikacja startuje na serwerze Waitress, bez trybu debug. Start z domyślnymi kluczami jest blokowany.

Odczyt tras jest publiczny. Dodawanie, edycja i usuwanie wymagają nagłówka `X-Admin-Token` zgodnego z `ADMIN_TOKEN`. Plik `.env` nie trafia do repozytorium i nie jest serwowany przez aplikację. Wzór jest w `.env.example`.

## API

| Metoda | Adres | Działanie |
| --- | --- | --- |
| GET | `/api/rides` | Lista wyjazdów, filtr `?cat=tor`, sortowanie `?sort=km` |
| GET | `/api/rides/<id>` | Jeden wyjazd |
| GET | `/api/stats` | Liczba wyjazdów, kilometry i kategorie |
| POST | `/api/rides` | Dodanie wyjazdu |
| PUT | `/api/rides/<id>` | Edycja wyjazdu |
| DELETE | `/api/rides/<id>` | Usunięcie wyjazdu |
| POST | `/api/contact` | Zapis wiadomości z formularza |
| GET | `/api/messages` | Lista wiadomości, wymaga kodu edycji |

Błędne dane formularza wracają z kodem 400 i opisem pól.

## Testy i audyt zależności

```powershell
.\.venv\Scripts\python.exe -m pytest
.\.venv\Scripts\python.exe -m pip_audit -r requirements.txt
```

Testy sprawdzają listę, filtr, sortowanie, statystyki, pełny CRUD, walidację, ochronę zapisu, nagłówki bezpieczeństwa i strony `/trasy` oraz `/dokumentacja`.

Ostatni audyt `requirements.txt` nie wykazał znanych podatności.
