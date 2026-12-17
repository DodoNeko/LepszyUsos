from django.contrib import messages
from django.db import transaction
from django.db.models import Avg, Count, Q
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from accounts.decorators import tylko_prowadzacy
from accounts.models import User
from .forms import AktywnoscForm, KursForm, OcenaWierszForm, PrzypiszStudentaForm
from .models import Aktywnosc, Kurs, Ocena



@tylko_prowadzacy
def panel_prowadzacego(request):
    kursy = Kurs.objects.filter(prowadzacy=request.user)
    return render(request, 'kursy/panel.html', {'kursy': kursy})


@tylko_prowadzacy
def dodaj_kurs(request):
    form = KursForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        kurs = form.save(commit=False)
        kurs.prowadzacy = request.user
        kurs.save()
        messages.success(request, f'Utworzono kurs „{kurs.nazwa}”.')
        return redirect('szczegoly_kursu', pk=kurs.pk)
    return render(request, 'kursy/kurs_form.html', {'form': form, 'tytul': 'Nowy kurs'})


@tylko_prowadzacy
def edytuj_kurs(request, pk):
    kurs = get_object_or_404(Kurs, pk=pk, prowadzacy=request.user)
    form = KursForm(request.POST or None, instance=kurs)
    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, 'Zapisano zmiany w kursie.')
        return redirect('szczegoly_kursu', pk=kurs.pk)
    return render(request, 'kursy/kurs_form.html', {'form': form, 'kurs': kurs, 'tytul': 'Edycja kursu'})


@tylko_prowadzacy
def usun_kurs(request, pk):
    kurs = get_object_or_404(Kurs, pk=pk, prowadzacy=request.user)
    if request.method == 'POST':
        nazwa = kurs.nazwa
        kurs.delete()
        messages.success(request, f'Usunięto kurs „{nazwa}”.')
        return redirect('panel_prowadzacego')
    return render(request, 'kursy/kurs_usun.html', {'kurs': kurs})


@tylko_prowadzacy
def szczegoly_kursu(request, pk):
    kurs = get_object_or_404(Kurs, pk=pk, prowadzacy=request.user)
    form = PrzypiszStudentaForm(request.POST or None, kurs=kurs)

    if request.method == 'POST' and form.is_valid():
        kurs.studenci.add(form.student)
        messages.success(request, f'Dodano studenta: {form.student} ({form.student.nr_albumu}).')
        return redirect('szczegoly_kursu', pk=kurs.pk)

    studenci = kurs.studenci.order_by('last_name', 'first_name')
    return render(request, 'kursy/szczegoly_kursu.html', {
        'kurs': kurs,
        'studenci': studenci,
        'form': form,
    })


@tylko_prowadzacy
@require_POST
def wypisz_studenta(request, pk, student_pk):
    kurs = get_object_or_404(Kurs, pk=pk, prowadzacy=request.user)
    student = get_object_or_404(User, pk=student_pk)
    kurs.studenci.remove(student)
    messages.info(request, f'Usunięto studenta {student} z kursu.')
    return redirect('szczegoly_kursu', pk=kurs.pk)

@tylko_prowadzacy
def szczegoly_kursu(request, pk):
    kurs = get_object_or_404(Kurs, pk=pk, prowadzacy=request.user)
    form = PrzypiszStudentaForm(request.POST or None, kurs=kurs)

    if request.method == 'POST' and form.is_valid():
        kurs.studenci.add(form.student)
        messages.success(request, f'Dodano studenta: {form.student} ({form.student.nr_albumu}).')
        return redirect('szczegoly_kursu', pk=kurs.pk)

    studenci = kurs.studenci.order_by('last_name', 'first_name')
    aktywnosci = kurs.aktywnosci.annotate(
        liczba_wystawionych=Count('oceny', filter=Q(oceny__wartosc__isnull=False)),
        srednia_ocen=Avg('oceny__wartosc'),
    )
    return render(request, 'kursy/szczegoly_kursu.html', {
        'kurs': kurs,
        'studenci': studenci,
        'aktywnosci': aktywnosci,
        'form': form,
    })


@tylko_prowadzacy
def dodaj_aktywnosc(request, pk):
    kurs = get_object_or_404(Kurs, pk=pk, prowadzacy=request.user)
    form = AktywnoscForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        aktywnosc = form.save(commit=False)
        aktywnosc.kurs = kurs
        aktywnosc.save()
        messages.success(request, f'Utworzono aktywność „{aktywnosc.nazwa}”. Możesz teraz wystawić oceny.')
        return redirect('oceny_aktywnosci', pk=kurs.pk, aktywnosc_pk=aktywnosc.pk)
    return render(request, 'kursy/aktywnosc_form.html', {
        'form': form,
        'kurs': kurs,
        'tytul': 'Nowa aktywność',
    })


@tylko_prowadzacy
def edytuj_aktywnosc(request, pk, aktywnosc_pk):
    kurs = get_object_or_404(Kurs, pk=pk, prowadzacy=request.user)
    aktywnosc = get_object_or_404(Aktywnosc, pk=aktywnosc_pk, kurs=kurs)
    form = AktywnoscForm(request.POST or None, instance=aktywnosc)
    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, 'Zapisano zmiany w aktywności.')
        return redirect('oceny_aktywnosci', pk=kurs.pk, aktywnosc_pk=aktywnosc.pk)
    return render(request, 'kursy/aktywnosc_form.html', {
        'form': form,
        'kurs': kurs,
        'aktywnosc': aktywnosc,
        'tytul': 'Edycja aktywności',
    })


@tylko_prowadzacy
def usun_aktywnosc(request, pk, aktywnosc_pk):
    kurs = get_object_or_404(Kurs, pk=pk, prowadzacy=request.user)
    aktywnosc = get_object_or_404(Aktywnosc, pk=aktywnosc_pk, kurs=kurs)
    if request.method == 'POST':
        nazwa = aktywnosc.nazwa
        aktywnosc.delete()
        messages.success(request, f'Usunięto aktywność „{nazwa}” wraz z jej ocenami.')
        return redirect('szczegoly_kursu', pk=kurs.pk)
    return render(request, 'kursy/aktywnosc_usun.html', {
        'kurs': kurs,
        'aktywnosc': aktywnosc,
    })


@tylko_prowadzacy
def oceny_aktywnosci(request, pk, aktywnosc_pk):
    kurs = get_object_or_404(Kurs, pk=pk, prowadzacy=request.user)
    aktywnosc = get_object_or_404(Aktywnosc, pk=aktywnosc_pk, kurs=kurs)
    studenci = kurs.studenci.order_by('last_name', 'first_name')
    istniejace = {o.student_id: o for o in aktywnosc.oceny.all()}

    wiersze = []
    for student in studenci:
        ocena_inst = istniejace.get(student.pk)
        form = OcenaWierszForm(
            request.POST or None,
            instance=ocena_inst,
            prefix=f's_{student.pk}',
            max_punktow=aktywnosc.max_punktow,
        )
        wiersze.append((student, form, ocena_inst))

    if request.method == 'POST':
        # najpierw walidujemy WSZYSTKIE wiersze (bez przerywania na pierwszym błędzie)
        wszystkie_poprawne = all([form.is_valid() for _, form, _ in wiersze])
        if wszystkie_poprawne:
            zapisano = 0
            usunieto = 0
            with transaction.atomic():
                for student, form, _ in wiersze:
                    wartosc = form.cleaned_data.get('wartosc')
                    punkty = form.cleaned_data.get('punkty')
                    komentarz = (form.cleaned_data.get('komentarz') or '').strip()

                    if wartosc is None and punkty is None and not komentarz:
                        if form.instance.pk:
                            form.instance.delete()
                            usunieto += 1
                    else:
                        ocena = form.save(commit=False)
                        ocena.aktywnosc = aktywnosc
                        ocena.student = student
                        ocena.komentarz = komentarz
                        ocena.save()
                        zapisano += 1

            komunikat = f'Zapisano wpisy ocen: {zapisano}.'
            if usunieto:
                komunikat += f' Wyczyszczono: {usunieto}.'
            messages.success(request, komunikat)
            return redirect('oceny_aktywnosci', pk=kurs.pk, aktywnosc_pk=aktywnosc.pk)
        else:
            messages.error(request, 'Popraw zaznaczone pola — nie zapisano zmian.')

    statystyki = aktywnosc.oceny.aggregate(
        liczba_wystawionych=Count('pk', filter=Q(wartosc__isnull=False)),
        srednia=Avg('wartosc'),
    )
    return render(request, 'kursy/oceny_aktywnosci.html', {
        'kurs': kurs,
        'aktywnosc': aktywnosc,
        'wiersze': wiersze,
        'statystyki': statystyki,
    })