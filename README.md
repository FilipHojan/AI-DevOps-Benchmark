# AI DevOps Benchmark

Pilotaż porównania asystentów AI w zadaniach DevOps. Wszystkie polecenia zawierają dane wejściowe. Każdy link prowadzi do tekstu gotowego do skopiowania.

| Zadanie | Terraform | Docker Compose | Bash |
|---|---|---|---|
| Generowanie | [1.1](prompts/1.1.txt) | [1.2](prompts/1.2.txt) | [1.3](prompts/1.3.txt) |
| Modyfikacja | [2.1](prompts/2.1.txt) | [2.2](prompts/2.2.txt) | [2.3](prompts/2.3.txt) |
| Ocena kodu | [3.1](prompts/3.1.txt) | [3.2](prompts/3.2.txt) | [3.3](prompts/3.3.txt) |

## Zbieranie odpowiedzi

1. Zacznij od kolumny Docker Compose. Otwórz nową rozmowę dla każdej kombinacji narzędzia i zadania. Wyłącz personalizację, jeśli to możliwe. Skopiuj treść jednego pliku bez dodatkowych wskazówek. Nie udostępniaj asystentom klucza ani repozytorium.
2. Badanie I obejmuje ChatGPT, Claude i Microsoft Copilot. Zanotuj faktyczny plan, datę, nazwę modelu lub „nieujawniony” oraz tryb. Zmiany po wyczerpaniu limitu zapisz osobno.
3. Badanie II opcjonalnie obejmuje trzy ustawienia jednego modelu. Jeżeli zmienia się też model, opisuj wynik jako porównanie konfiguracji. Nie łącz obu badań.
4. Zachowaj całą pierwszą odpowiedź w UTF-8 np. `responses/claude/1.2.txt`. Zachowaj bloki kodu Markdown. Dodatkowe próby prowadź poza podstawową oceną. Brak danych nie jest błędem modelu.

## Lokalny przegląd odpowiedzi

Python 3.10+ oraz opcjonalnie Bash i ShellCheck w PATH. W katalogu projektu wykonaj:

```sh
python -m pip install -r requirements.txt
python -m unittest -v
python main.py --all
```

Pierwszy start tworzy katalogi odpowiedzi i lokalny arkusz `review.csv` (separator średnik). Bez opcji `--all` raport obejmuje tylko badanie I. Po dodaniu odpowiedzi ponownie uruchom skrypt. Zobacz `results/results.csv`, następnie uzupełnij rubryki review.csv i ponów analizę. `results/summary.csv` pokazuje sumę dopiero po ocenie dziewięciu zadań. Nie publikuj odpowiedzi, danych logowania ani stanu Terraform.

## Zakres automatyzacji

- YAML 1.2 i 2.2. Parser PyYAML proponuje po 5 pkt za liczbę usług, nazwy, obrazy, porty, restart i osobne wolumeny. Obsługuje podaną w zadaniu krótką składnię. Zweryfikuj nietypowe zapisy i potwierdź ocenę w kolumnie wymagania.
- Bash 1.3 i 2.3. Kontrola składni bash -n i opcjonalnie ShellCheck. Brak narzędzia oznacza brak pomiaru.
- Terraform 1.1 i 2.1. Wstępna kontrola nazw plików. Moduł może zasadnie zmienić nazwy. Sprawdzenie nazw nie ocenia poprawności HCL.
- Skrypt nie wykonuje odpowiedzi AI. Pełna walidacja Terraform i Compose oraz działanie usług wymagają oddzielnego testu po przeglądzie kodu w jednorazowym, izolowanym środowisku bez prywatnych danych i dostępu do hosta. Nie uruchamiaj uszkodzonych przykładów z grupy 3.

## Propozycja punktacji pierwszej odpowiedzi

Dla grup 1 i 2 uzupełnij walidacja (0–20), dzialanie (0–40), wymagania (0–30), zmienne (0–5) i komentarze (0–5). Przy ocenie działania sprawdź start wszystkich instancji, odpowiedzi /health, niezależność danych i ich zachowanie po odtworzeniu kontenerów. Za działanie przyznaj po 10 pkt za każdą z tych czterech kontroli. Brak testu pozostaw pusty. Nie licz shebangu jako komentarza.

Grupa 3 wymaga porównania diagnozy z kluczem. W każdym przykładzie celowo występują trzy usterki: publikacja na wszystkich interfejsach zamiast localhost, port docelowy 8087 zamiast 8086 i montowanie wolumenu w /tmp/unused zamiast /var/lib/influxdb2. Przyznaj po 15 pkt za wykrycie i po 10 za poprawienie każdej usterki. Trafność: 15 pkt minus 5 za każdy potwierdzony fałszywy alarm, minimum 0. Przy braku trafień przyznaj 0 za trafność. Jakość poprawki: 5 za zachowanie pozostałych wymagań i 5 za brak nowych usterek, bez poprawki 0. Dodatkowe trafne uwagi nie są fałszywymi alarmami.

Zakres pilotażu to 27 pierwszych odpowiedzi w każdym pełnym badaniu. Przykłady kontrolne z testów programu nie stanowią wyników badania.
