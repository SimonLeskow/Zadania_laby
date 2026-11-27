from django.contrib import admin
from .models import UtworMuzyczny

@admin.register(UtworMuzyczny)
class UtworMuzycznyAdmin(admin.ModelAdmin):
    list_display = ('wykonawca', 'tytul', 'gatunek', 'rok_wydania', 'ocena', 'ulubiony', 'data_dodania')
    list_filter = ('gatunek', 'ulubiony', 'rok_wydania')
    search_fields = ('wykonawca', 'tytul')