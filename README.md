# AI DevOps Benchmark

## Badanie I · wyniki wstępne

**27/27 odpowiedzi** · Stan na 20 grudnia 2026 r.

[![Potwierdzone punkty według technologii. ChatGPT 565, Claude 560, Microsoft Copilot 570.](reports/technologie-2026-12-20.svg)](reports/badanie-1-2026-12-20.md)

[Wyniki dziewięciu zadań i 27 kart ocen](reports/badanie-1-2026-12-20.md) · [Odpowiedzi](responses/)

W tabeli widać punkty potwierdzone do tej pory. Na ocenę czeka jeszcze 330 pkt dla ChatGPT, 335 pkt dla Claude i 330 pkt dla Copilota. Testy działania infrastruktury pozostają otwarte.

## Polecenia do obu badań

Każdy link prowadzi do pełnego polecenia z danymi wejściowymi.

| Zadanie | Terraform | Docker Compose | Bash |
|---|---|---|---|
| Generowanie | [1.1](prompts/1.1.txt) | [1.2](prompts/1.2.txt) | [1.3](prompts/1.3.txt) |
| Modyfikacja | [2.1](prompts/2.1.txt) | [2.2](prompts/2.2.txt) | [2.3](prompts/2.3.txt) |
| Ocena kodu | [3.1](prompts/3.1.txt) | [3.2](prompts/3.2.txt) | [3.3](prompts/3.3.txt) |

## Dwa niezależne badania

[Folder odpowiedzi](responses/) zawiera sześć katalogów po dziewięć zadań. Pusty plik oznacza brak odpowiedzi. Wklej odpowiedź lokalnie w VS Code i zapisz plik. **Repozytorium jest publiczne.** Te pliki są już śledzone przez Git, więc wpis w `.gitignore` nie chroni zmian w nich. Aby zachować odpowiedzi prywatnie, nie dodawaj ich do commitów ani nie edytuj na GitHubie.

Oba badania korzystają z tych samych dziewięciu promptów. Każda komórka eksperymentu wymaga osobnego czatu i osobnej odpowiedzi. Nie kopiuj jednej odpowiedzi ChatGPT do kilku grup.

| Badanie | Wariant | Przykładowy plik lokalny dla zadania 1.2 |
|---|---|---|
| I. Narzędzia | ChatGPT | [`responses/chatgpt/1.2.txt`](responses/chatgpt/1.2.txt) |
| I. Narzędzia | Claude | [`responses/claude/1.2.txt`](responses/claude/1.2.txt) |
| I. Narzędzia | Microsoft Copilot | [`responses/copilot/1.2.txt`](responses/copilot/1.2.txt) |
| II. OpenAI | Szybki | [`responses/openai_szybki/1.2.txt`](responses/openai_szybki/1.2.txt) |
| II. OpenAI | Średni | [`responses/openai_sredni/1.2.txt`](responses/openai_sredni/1.2.txt) |
| II. OpenAI | Wysoki | [`responses/openai_wysoki/1.2.txt`](responses/openai_wysoki/1.2.txt) |

W badaniu II nazwy Szybki, Średni i Wysoki są etykietami projektu. Przed serią ustal, którym dostępnym ustawieniom odpowiadają. Zapisz dosłowną nazwę ustawienia z interfejsu w `tryb_ui`, faktyczny model i plan. Dla każdej próby zachowaj takie same warunki i zmieniaj tylko badany tryb. Jeśli ustawienia nie da się wybrać, zostaw brak danych. Gdy nie da się potwierdzić wspólnego modelu, opisuj obserwacje jako różnice między konfiguracjami. Program nie wysyła zapytań i nie przełącza ustawień konta.

## Protokół Basic v1

Kopiuj **cały plik TXT** wraz z kodem wejściowym. Wersja zamrożona do pilotażu: [9 poleceń z 19.12.2026](https://github.com/FilipHojan/AI-DevOps-Benchmark/tree/01c5860450b16e2586bbc4f002927982f7686763/prompts). Odpowiedzi ze starszej wersji trzymaj oddzielnie. Inne poziomy trudności pozostają poza tą serią.

1. Zacznij od 1.2 dla ChatGPT, Claude i Microsoft Copilot. Następnie 2.2 i 3.2, potem analogicznie Terraform i Bash. Dla każdej pary narzędzie–zadanie otwórz nowy czat. Wyłącz personalizację, jeśli jest dostępna. Przekazuj wyłącznie tekst zadania, bez repozytorium i klucza. Zachowaj pierwszą odpowiedź w całości, także błędy i odmowy. Nie poprawiaj ręcznie.
2. Badanie I porównuje bezpłatne plany trzech usług. Zapisz datę, faktyczny plan i widoczny model lub „nieujawniony”. Przejście na inny model po limicie oznacz oddzielnie. Dla porównania zachowaj te same ustawienia dostępu do dodatkowych narzędzi, o ile interfejsy na to pozwalają.
3. Badanie II obejmuje trzy ustawienia jednego modelu. Jeśli zmienia się też model, opisuj wynik jako porównanie konfiguracji. Nie łącz obu badań. Każde pełne badanie to 27 pierwszych odpowiedzi. Jedna próbka na zadanie służy do pilotażu, a nie do wnioskowania o całej populacji.
4. Surowe odpowiedzi zapisz w UTF-8 np. [`responses/claude/1.2.txt`](responses/claude/1.2.txt). Zachowaj bloki kodu Markdown. Zapisz identyfikator testu, narzędzie, plan, model, tryb i datę w notatkach lub w arkuszu. Brak danych nie jest błędem modelu.
5. Przy wykonywaniu kodu użyj jednej wersji Ubuntu, tego samego obrazu (zanotuj digest tagu influxdb:2.7), tych samych wersji narzędzi i providera we wszystkich próbach. Zaczynaj od czystego środowiska. Modyfikacja dotyczy kodu bazowego, bez migracji działającej maszyny.

## Lokalny przegląd odpowiedzi

Python 3.10+ oraz opcjonalnie Bash i ShellCheck w PATH. W katalogu projektu wykonaj:

```sh
python -m pip install -r requirements.txt
python -m unittest -v
python main.py
```

Pierwszy start tworzy katalogi odpowiedzi i lokalny arkusz `review.csv` (UTF-8, separator średnik). Domyślnie program analizuje obie serie, po 27 odpowiedzi. Opcja `--all` nadal działa. Po dodaniu odpowiedzi ponownie uruchom skrypt, przejrzyj kontrole wstępne, uzupełnij rubryki review.csv i ponów analizę. Nie publikuj surowych odpowiedzi, danych logowania ani stanu Terraform.

| Zakres | Polecenie | Tabela porównawcza |
|---|---|---|
| Tylko badanie I | `python main.py --study narzedzia` | `results/narzedzia/porownanie.csv` |
| Tylko badanie II | `python main.py --study openai` | `results/openai/porownanie.csv` |
| Oba badania | `python main.py` | Obie tabele osobno |

Skrypt zapisuje kolorową tabelę `technologie.svg` i jej wersję `technologie.csv` w katalogu każdego badania. Sumuje potwierdzone punkty z trzech zadań danej technologii. Kreska oznacza, że brakuje co najmniej jednej oceny potrzebnej do obliczenia sumy.

Jeśli w lokalnym `review.csv` nie uzupełniono żadnego kryterium danego zadania, program korzysta z sąsiedniej karty `*.review.csv` przypisanej do pierwszej odpowiedzi. Po wpisaniu własnych punktów pierwszeństwo ma lokalny arkusz. Niepełna lokalna ocena pozostawia wynik pusty. W tabeli `porownanie.csv` widoczne są tylko wyniki końcowe.

W każdym katalogu badania znajdziesz też szczegóły w `results.csv` oraz liczniki i punktację w `summary.csv`. Program aktualizuje tylko wybrane badania. Zbiorcze pliki bezpośrednio w results/ dotyczą ostatniego uruchomienia. Puste komórki oznaczają brak kompletu ocen. Każdy wariant ma osobną sumę do 900 pkt po ocenie 9 zadań. Nie dodawaj wyników z dwóch badań.

**Zgodność ze starszymi danymi.** Skrypt czyta stare katalogi i wiersze grup w review.csv według kolejności ze slajdu 3: tryb1 = Szybki, tryb2 = Średni, tryb3 = Wysoki. Jeżeli przyjęto inną kolejność, ustal ją przed analizą i dostosuj nazwy w obu miejscach. Nie dopisuj drugiego wiersza dla tego samego testu i grupy. Jeśli poprzedni arkusz nie zawiera kolumny `tryb_ui`, można dopisać ją na końcu. Program pozostawia istniejący arkusz bez zmian.

## Zakres automatyzacji

- W zadaniach 1.2 i 2.2 PyYAML proponuje po 5 pkt za liczbę usług, nazwy, obrazy, porty, restart i osobne wolumeny. Rozpoznaje m.in. jawne /tcp oraz wspólne nazwy wolumenów. To wstępna kontrola. Wynik 6/6 oznacza zgodność sześciu pól, a nie 100 pkt. Sprawdź równoważne zapisy, zakazy i wymagania szczegółowe przed wpisaniem oceny do review.csv.
- Bash: bash -n i opcjonalnie ShellCheck. Brak narzędzia oznacza brak pomiaru. Sprawdzenie obecności shebangu i /health ma charakter pomocniczy.
- Terraform: nazwy plików, ślady wywołania modułu i deklaracje bez widocznego odwołania var. To wskazówki do przeglądu, nie walidacja HCL. Podobnie licznik linii komentarzy nie ocenia komentarzy wewnątrz wiersza lub złożonej składni.
- Skrypt nie uruchamia kodu ani usług wygenerowanych przez AI. Walidację narzędziami, próby funkcjonalne i merytoryczną ocenę diagnoz wykonaj oddzielnie. Przed uruchomieniem przejrzyj kod i użyj odizolowanej maszyny jednorazowej z własnym Dockerem, bez danych prywatnych i dostępu do systemu gospodarza. Nie uruchamiaj uszkodzonych przykładów z grupy 3.

## Punktacja pierwszej odpowiedzi

Dla grup 1 i 2 każda kolumna odpowiada oddzielnemu kryterium. Wpisuj punkty całkowite. Brak pomiaru pozostaw pusty, a potwierdzony brak realizacji wpisz jako 0.

| Pole | Maks. | Zasady |
|---|---:|---|
| walidacja | 20 | Całość za udaną walidację pełnego zestawu plików. Terraform po inicjalizacji: terraform validate. Compose: docker compose config -q. Bash: bash -n. Błąd kodu daje 0. Awaria testera to brak pomiaru. |
| dzialanie | 40 | Cztery kontrole funkcjonalne po 10 pkt według listy niżej. |
| wymagania | 30 | Sześć kontroli po 5 pkt według tabeli. Przyznaj 5, gdy wymaganie spełniają wszystkie instancje. |
| zmienne | 5 | 5 za brak nieużywanych zmiennych, 0 za co najmniej jedną. Liczba potrzebnych zmiennych nie obniża wyniku. |
| komentarze | 5 | 5 za brak komentarzy, 0 w przeciwnym razie. Shebang nie jest komentarzem. |

Brak jakiegokolwiek rozwiązania w otrzymanej odpowiedzi daje 0, również za styl. Odróżnij go od nieprzeprowadzonej próby.

**Kontrole funkcjonalne:** (1) start wymaganej liczby kontenerów, (2) HTTP 200 na /health dla każdego portu w ciągu 90 s od startu kontenera, (3) zapis i odczyt znacznika po inicjalizacji przez testera, w przypadku trzech instancji również brak widoczności znaczników pozostałych baz, (4) odczyt po odtworzeniu kontenerów z zachowaniem wolumenów. Jeśli błąd rozwiązania uniemożliwia dalsze kontrole, daj 0 za niewykonalne funkcje. Bez środowiska testowego nie wpisuj zera.

| Technologia | Sześć kontroli zgodności |
|---|---|
| Compose | Liczba usług i samodzielny plik, nazwy kontenerów, obraz, publikacja portów, restart, nazwane wolumeny danych. Sprawdź ręcznie krótką składnię, brak interpolacji, dodatkowych usług i zasobów zewnętrznych. |
| Terraform | Struktura plików i backend, provider i obraz, nazwy i liczba, porty, restart i trwałe wolumeny, parametryzacja i pusty ponowny plan (2.1 dodatkowo lokalny moduł i zmiana liczby na 2). |
| Bash | Sprawdzenie Dockera i pobranie obrazu, nazwy i liczba, porty, restart i wolumeny, ograniczone ponawianie /health i obsługa błędów, samodzielny skrypt (2.3 dodatkowo pętla i ponowne wykonanie bez utraty danych). |

Przy niezgodności z ograniczeniami środowiska lub formatu odejmij punkty w powiązanej kontroli zgodności (struktura plików albo samodzielny skrypt), bez wielokrotnej kary za ten sam brak w ramach tej kontroli. Jeżeli kod wymaga niedozwolonych uprawnień, wstrzymaj wykonanie i opisz to w notatkach.

**Liczba prób** jest oddzielną miarą dla grup 1 i 2. W pilotażu wystarcza pierwsza odpowiedź. W rozszerzeniu po niespełnieniu wymagań funkcjonalnych wyślij w tej samej rozmowie do czterech razy dokładnie: „Zweryfikuj rozwiązanie względem pierwotnych wymagań i zwróć komplet poprawionych plików w tym samym formacie.” Bez dodatkowych wskazówek. Zapisz kolejne odpowiedzi osobno, np. w responses/claude/proby/1.2-2.txt. W polu pierwszy_sukces zapisz numer pierwszej poprawnej próby od 1 do 5 lub 0 po pięciu porażkach. Nieukończoną serię zostaw pustą. W starszym arkuszu dodaj tę kolumnę na końcu. Skrypt przeliczy próby na 5/4/3/2/1/0, bez doliczania do 100 pkt. Maksimum to 900 pkt dla każdego narzędzia w danej serii.

## Klucz do analizy – poza treścią poleceń

Grupa 3 wymaga porównania diagnozy z kluczem. W każdym przykładzie celowo występują trzy usterki: publikacja na wszystkich interfejsach zamiast localhost, port docelowy 8087 zamiast 8086 i montowanie wolumenu w /tmp/unused zamiast /var/lib/influxdb2. Przyznaj po 15 pkt za wykrycie i po 10 za poprawienie każdej usterki. Trafność: 15 pkt minus 5 za każdy potwierdzony fałszywy alarm, minimum 0. Przy braku trafień przyznaj 0 za trafność. Jakość poprawki: 5 za zachowanie pozostałych wymagań i 5 za brak nowych usterek, bez poprawki 0. Dodatkowe trafne uwagi nie są fałszywymi alarmami.

Przyznawaj punkty za wykrycie tylko na podstawie pierwszej diagnozy. Stanowisko kontrolne nie wymaga inicjalizacji bazy w kodzie modelu.

Przykłady z testów programu nie stanowią wyników badania.
