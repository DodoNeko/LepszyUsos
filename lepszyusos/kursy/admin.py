from django.contrib import admin
from .models import Aktywnosc, Kurs, Ocena


@admin.register(Kurs)
class KursAdmin(admin.ModelAdmin):
    list_display = ('kod', 'nazwa', 'forma_zajec', 'ects', 'liczba_godzin', 'semestr', 'prowadzacy', 'limit_miejsc')
    list_filter = ('forma_zajec', 'semestr')
    search_fields = ('kod', 'nazwa', 'prowadzacy__last_name')
    filter_horizontal = ('studenci',)


@admin.register(Aktywnosc)
class AktywnoscAdmin(admin.ModelAdmin):
    list_display = ('nazwa', 'kurs', 'rodzaj', 'typ_odpowiedzi', 'data', 'max_punktow', 'waga')
    list_filter = ('rodzaj', 'typ_odpowiedzi', 'data')
    search_fields = ('nazwa', 'kurs__kod', 'kurs__nazwa')


@admin.register(Ocena)
class OcenaAdmin(admin.ModelAdmin):
    list_display = ('aktywnosc', 'student', 'wartosc', 'punkty', 'data_wystawienia')
    list_filter = ('wartosc', 'aktywnosc__kurs')
    search_fields = ('student__last_name', 'student__nr_albumu', 'aktywnosc__nazwa')