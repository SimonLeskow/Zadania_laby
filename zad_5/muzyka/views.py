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