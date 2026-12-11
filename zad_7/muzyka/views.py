import json
from django.core.exceptions import ValidationError
from django.db import DatabaseError
from django.views.decorators.http import require_POST
from django.shortcuts import render
from django.http import JsonResponse
from .models import UtworMuzyczny


def index(request):
    return render(request, 'muzyka/index.html')


def api_utwory(request):
    wykonawca_filter = request.GET.get('wykonawca')
    ulubione_filter = request.GET.get('ulubiony')
    sort_param = request.GET.get('sort')

    utwory = UtworMuzyczny.objects.all()

    if wykonawca_filter:
        utwory = utwory.filter(wykonawca__icontains=wykonawca_filter)

    if ulubione_filter and ulubione_filter.lower() == 'true':
        utwory = utwory.filter(ulubiony=True)

    if sort_param == 'rok_asc':
        utwory = utwory.order_by('rok_wydania')        
    elif sort_param == 'rok_desc':
        utwory = utwory.order_by('-rok_wydania')     
    else:
        utwory = utwory.order_by('-id')              

    data = [{
        "id": u.id,
        "wykonawca": u.wykonawca,
        "tytul": u.tytul,
        "gatunek": u.gatunek,
        "rok_wydania": u.rok_wydania,
        "ocena": u.ocena,
        "ulubiony": u.ulubiony,
        "opis": u.opisowa_ocena
    } for u in utwory]
    return JsonResponse({"items": data})


def api_autorzy(request):
    autorzy = UtworMuzyczny.objects.values_list('wykonawca', flat=True).distinct()
    return JsonResponse({"authors": list(autorzy)})

@require_POST
def api_dodaj_utwor(request):
    try:
        data = json.loads(request.body)
    except (ValueError, UnicodeDecodeError):
        return JsonResponse({'ok': False, 'error': 'Niepoprawny JSON.'}, status=400)
    if not isinstance(data, dict):
        return JsonResponse({'ok': False, 'error': 'Oczekiwano obiektu JSON.'}, status=400)

    try:
        values = {}
        for field, limit in [('wykonawca', 150), ('tytul', 150), ('gatunek', 50)]:
            value = data.get(field)
            if not isinstance(value, str) or not value.strip() or len(value.strip()) > limit:
                raise ValueError(f'Pole {field}: podaj tekst o długości 1–{limit} znaków.')
            values[field] = value.strip()
        for field, minimum, maximum in [('rok_wydania', 1, 9999), ('ocena', 0, 100)]:
            value = data.get(field)
            if type(value) is not int and not (isinstance(value, str) and value.strip().isascii() and value.strip().isdigit()):
                raise ValueError(f'Pole {field}: podaj liczbę całkowitą.')
            number = int(value)
            if not minimum <= number <= maximum:
                raise ValueError(f'Pole {field}: zakres {minimum}–{maximum}.')
            values[field] = number
        opis = data.get('opisowa_ocena', '')
        ulubiony = data.get('ulubiony', False)
        if not isinstance(opis, str) or type(ulubiony) is not bool:
            raise ValueError('Niepoprawny opis lub wartość pola ulubiony.')
        utwor = UtworMuzyczny(**values, opisowa_ocena=opis.strip(), ulubiony=ulubiony)
        utwor.full_clean()
        utwor.save()
    except (ValueError, ValidationError) as exc:
        return JsonResponse({'ok': False, 'error': str(exc)}, status=400)
    except DatabaseError:
        return JsonResponse({'ok': False, 'error': 'Nie udało się zapisać albumu.'}, status=500)
    return JsonResponse({'ok': True, 'id': utwor.id, 'wykonawca': utwor.wykonawca, 'tytul': utwor.tytul}, status=201)

def cors_test(request):
    return JsonResponse({
        "message": "Odpowiedz z Django",
        "status": "ok"
    })