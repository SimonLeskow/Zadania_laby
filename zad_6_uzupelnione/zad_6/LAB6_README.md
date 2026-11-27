# Laboratorium 6 – katalog muzyki

Zmienione pliki: `muzyka/views.py`, `muzyka/urls.py`, `muzyka/templates/muzyka/index.html`, `muzyka/tests.py`. Model, migracje, baza danych i ustawienia pozostają bez zmian.

## Uruchomienie
W dotychczasowym środowisku wirtualnym projektu (z Django):

```sh
python manage.py migrate
python manage.py check
python manage.py test muzyka
python manage.py runserver
```

Otwórz http://127.0.0.1:8000/. Jeżeli Django nie jest zainstalowane, zainstaluj wersję zgodną z dotychczasowym środowiskiem projektu.

## Testy ręczne
Dodaj np. wykonawcę Test, tytuł Album, gatunek Rock, rok 2024, ocenę 85. Otwórz DevTools (F12) → Network i sprawdź POST /api/utwory/dodaj/ (201), następnie GET /api/utwory/ i /api/autorzy/. Formularz powinien zostać zresetowany, a utwór pojawić się na liście. Filtry wykonawcy i ulubionych są czyszczone celowo, by nowy rekord nie był ukryty; sortowanie pozostaje bez zmian.

Testy błędów: w konsoli przeglądarki na stronie lokalnej wykonaj:

```js
const token = document.querySelector('[name=csrfmiddlewaretoken]').value;
const payload = {wykonawca: 'Test', tytul: 'Album', gatunek: 'Rock', rok_wydania: 2024, ocena: 85};
async function testPost(body, csrf = token) {
  const r = await fetch('/api/utwory/dodaj/', {
    method: 'POST', headers: {'Content-Type': 'application/json', 'X-CSRFToken': csrf}, body
  });
  console.log(r.status, await r.text());
}
await testPost(JSON.stringify({...payload, tytul: ''})); // 400
await testPost('{'); // 400
await testPost(JSON.stringify({...payload, ocena: 101})); // 400
await testPost(JSON.stringify(payload), ''); // 403
```

Oczekiwane wyniki, nie wyniki wykonanych testów. W środowisku przygotowania projektu sprawdzono składnię Python i JavaScript; Django nie było dostępne, dlatego testy wykonawcze i wdrożenie wymagają uruchomienia przez użytkownika.

## Publikacja
W istniejącym repozytorium skopiuj zmienione pliki. Wykonuj commity po kolejnych etapach, a następnie push. ZIP nie zawiera historii Git. Na PythonAnywhere w konsoli Bash przejdź do katalogu repozytorium, aktywuj dotychczasowy virtualenv, wykonaj `git pull`, `python manage.py migrate`, `python manage.py check`, `python manage.py test muzyka`. Sprawdź konfigurację WSGI (`zad_6.settings`) i `ALLOWED_HOSTS` (w pliku źródłowym lista jest pusta; na serwerze musi zawierać właściwą domenę). Użyj produkcyjnego klucza SECRET_KEY i DEBUG=False w konfiguracji serwera. W zakładce Web kliknij Reload. Sprawdź formularz na stronie publicznej. Nie nadpisuj serwerowej bazy SQLite bazą z ZIP.
