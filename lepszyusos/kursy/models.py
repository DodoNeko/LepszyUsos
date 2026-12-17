from django.conf import settings
from django.db import models
from decimal import Decimal
from django.utils import timezone
from django.core.validators import MinValueValidator

class Kurs(models.Model):
    class FormaZajec(models.TextChoices):
        WYKLAD = 'wyklad', 'Wykład'
        LABORATORIA = 'laboratoria', 'Laboratoria'
        CWICZENIA = 'cwiczenia', 'Ćwiczenia'
        SEMINARIUM = 'seminarium', 'Seminarium'

    nazwa = models.CharField('nazwa przedmiotu', max_length=150)
    kod = models.CharField('kod kursu', max_length=20, unique=True)
    forma_zajec = models.CharField(
        'forma zajęć',
        max_length=20,
        choices=FormaZajec.choices,
        default=FormaZajec.WYKLAD,
    )
    ects = models.PositiveSmallIntegerField('punkty ECTS', default=3)
    liczba_godzin = models.PositiveSmallIntegerField('liczba godzin', default=30)
    semestr = models.CharField('semestr', max_length=30, help_text='Np. 2026/2027Z')
    opis = models.TextField('opis i warunki zaliczenia', blank=True)
    limit_miejsc = models.PositiveIntegerField('limit miejsc', default=30)

    prowadzacy = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='prowadzone_kursy',
        verbose_name='prowadzący',
    )
    studenci = models.ManyToManyField(
        settings.AUTH_USER_MODEL,
        blank=True,
        related_name='zapisane_kursy',
        verbose_name='zapisani studenci',
    )
    utworzono = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = 'kurs'
        verbose_name_plural = 'kursy'
        ordering = ['nazwa']

    def __str__(self):
        return f'{self.kod} – {self.nazwa} ({self.get_forma_zajec_display()})'

    @property
    def liczba_studentow(self):
        return self.studenci.count()

    @property
    def czy_pelny(self):
        return self.liczba_studentow >= self.limit_miejsc
        
    @property
    def kolor_formy(self):
        kolory = {
            self.FormaZajec.WYKLAD: 'text-bg-primary',
            self.FormaZajec.CWICZENIA: 'text-bg-warning',
            self.FormaZajec.LABORATORIA: 'text-bg-success',
            self.FormaZajec.SEMINARIUM: 'text-bg-dark',
        }
        return kolory.get(self.forma_zajec, 'text-bg-secondary')

class Aktywnosc(models.Model):
    class Rodzaj(models.TextChoices):
        KOLOKWIUM = 'kolokwium', 'Kolokwium'
        EGZAMIN = 'egzamin', 'Egzamin'
        WEJSCIOWKA = 'wejsciowka', 'Wejściówka'

    class TypOdpowiedzi(models.TextChoices):
        PISEMNA = 'pisemna', 'Odpowiedź pisemna'
        USTNA = 'ustna', 'Odpowiedź ustna'

    kurs = models.ForeignKey(
        Kurs,
        on_delete=models.CASCADE,
        related_name='aktywnosci',
        verbose_name='kurs',
    )
    nazwa = models.CharField(
        'nazwa / temat',
        max_length=150,
        help_text='Np. Kolokwium 1 – bazy relacyjne',
    )
    rodzaj = models.CharField(
        'rodzaj aktywności',
        max_length=20,
        choices=Rodzaj.choices,
        default=Rodzaj.KOLOKWIUM,
    )
    typ_odpowiedzi = models.CharField(
        'typ odpowiedzi',
        max_length=20,
        choices=TypOdpowiedzi.choices,
        default=TypOdpowiedzi.PISEMNA,
    )
    data = models.DateField('data', default=timezone.localdate)
    godzina = models.TimeField('godzina', null=True, blank=True)
    max_punktow = models.DecimalField(
        'maksymalna liczba punktów',
        max_digits=5,
        decimal_places=1,
        null=True,
        blank=True,
        validators=[MinValueValidator(Decimal('0.1'))],
        help_text='Opcjonalnie, jeśli punktujesz prace.',
    )
    waga = models.DecimalField(
        'waga oceny',
        max_digits=4,
        decimal_places=2,
        default=Decimal('1.00'),
        validators=[MinValueValidator(Decimal('0.01'))],
        help_text='Przyda się później do średniej ważonej (np. 1.0 wejściówka, 2.0 kolokwium, 3.0 egzamin).',
    )
    dodatkowe_informacje = models.TextField(
        'dodatkowe informacje',
        blank=True,
        help_text='Opcjonalnie: zakres materiału, sala, dozwolone pomoce.',
    )
    utworzono = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = 'aktywność'
        verbose_name_plural = 'aktywności'
        ordering = ['-data', '-utworzono']

    def __str__(self):
        return f'{self.nazwa} ({self.get_rodzaj_display()}) – {self.kurs.kod}'

    @property
    def kolor_rodzaju(self):
        kolory = {
            self.Rodzaj.EGZAMIN: 'text-bg-danger',
            self.Rodzaj.KOLOKWIUM: 'text-bg-primary',
            self.Rodzaj.WEJSCIOWKA: 'text-bg-info',
        }
        return kolory.get(self.rodzaj, 'text-bg-secondary')


class Ocena(models.Model):
    OCENA_CHOICES = [
        (Decimal('2.0'), '2,0 (ndst)'),
        (Decimal('3.0'), '3,0 (dst)'),
        (Decimal('3.5'), '3,5 (dst+)'),
        (Decimal('4.0'), '4,0 (db)'),
        (Decimal('4.5'), '4,5 (db+)'),
        (Decimal('5.0'), '5,0 (bdb)'),
    ]

    aktywnosc = models.ForeignKey(
        Aktywnosc,
        on_delete=models.CASCADE,
        related_name='oceny',
        verbose_name='aktywność',
    )
    student = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='oceny',
        verbose_name='student',
    )
    wartosc = models.DecimalField(
        'ocena',
        max_digits=2,
        decimal_places=1,
        choices=OCENA_CHOICES,
        null=True,
        blank=True,
    )
    punkty = models.DecimalField(
        'punkty',
        max_digits=5,
        decimal_places=1,
        null=True,
        blank=True,
    )
    komentarz = models.CharField('komentarz', max_length=255, blank=True)
    data_wystawienia = models.DateTimeField('ostatnia zmiana', auto_now=True)

    class Meta:
        verbose_name = 'ocena'
        verbose_name_plural = 'oceny'
        constraints = [
            models.UniqueConstraint(
                fields=['aktywnosc', 'student'],
                name='unikalna_ocena_studenta_w_aktywnosci',
            ),
        ]

    def __str__(self):
        ocena = self.get_wartosc_display() if self.wartosc is not None else 'brak'
        return f'{self.student} – {self.aktywnosc.nazwa}: {ocena}'