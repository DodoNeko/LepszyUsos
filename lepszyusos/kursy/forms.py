from django import forms
from accounts.forms import BootstrapMixin
from accounts.models import User
from decimal import Decimal
from .models import Aktywnosc, Kurs, Ocena

class KursForm(BootstrapMixin, forms.ModelForm):
    class Meta:
        model = Kurs
        fields = (
            'kod',
            'nazwa',
            'forma_zajec',
            'ects',
            'liczba_godzin',
            'semestr',
            'limit_miejsc',
            'opis',
        )
        widgets = {
            'opis': forms.Textarea(attrs={'rows': 4}),
        }

class PrzypiszStudentaForm(BootstrapMixin, forms.Form):
    nr_albumu = forms.CharField(
        label='Numer albumu studenta',
        max_length=10,
        widget=forms.TextInput(attrs={'placeholder': 'np. 123456'}),
    )

    def __init__(self, *args, kurs=None, **kwargs):
        super().__init__(*args, **kwargs)
        self.kurs = kurs
        self.student = None

    def clean_nr_albumu(self):
        nr = self.cleaned_data['nr_albumu'].strip()
        try:
            student = User.objects.get(nr_albumu=nr, role=User.Role.STUDENT, is_superuser=False)
        except User.DoesNotExist:
            raise forms.ValidationError('Nie znaleziono studenta o podanym numerze albumu.')

        if self.kurs and self.kurs.studenci.filter(pk=student.pk).exists():
            raise forms.ValidationError('Ten student jest już zapisany na ten kurs.')

        if self.kurs and self.kurs.czy_pelny:
            raise forms.ValidationError('Osiągnięto limit miejsc na tym kursie.')

        self.student = student
        return nr

class AktywnoscForm(BootstrapMixin, forms.ModelForm):
    class Meta:
        model = Aktywnosc
        fields = (
            'nazwa',
            'rodzaj',
            'typ_odpowiedzi',
            'data',
            'godzina',
            'max_punktow',
            'waga',
            'dodatkowe_informacje',
        )
        widgets = {
            'data': forms.DateInput(attrs={'type': 'date'}, format='%Y-%m-%d'),
            'godzina': forms.TimeInput(attrs={'type': 'time'}, format='%H:%M'),
            'max_punktow': forms.NumberInput(attrs={'step': '0.1', 'min': '0.1'}),
            'waga': forms.NumberInput(attrs={'step': '0.01', 'min': '0.01'}),
            'dodatkowe_informacje': forms.Textarea(attrs={'rows': 3}),
        }


class OcenaWierszForm(BootstrapMixin, forms.ModelForm):
    wartosc = forms.TypedChoiceField(
        label='Ocena',
        choices=[('', '— brak —')] + Ocena.OCENA_CHOICES,
        coerce=Decimal,
        empty_value=None,
        required=False,
        widget=forms.Select(attrs={'class': 'form-select form-select-sm'}),
    )

    class Meta:
        model = Ocena
        fields = ('wartosc', 'punkty', 'komentarz')
        widgets = {
            'punkty': forms.NumberInput(attrs={
                'class': 'form-control form-control-sm',
                'step': '0.1',
                'min': '0',
                'placeholder': 'pkt',
            }),
            'komentarz': forms.TextInput(attrs={
                'class': 'form-control form-control-sm',
                'placeholder': 'opcjonalny komentarz...',
            }),
        }

    def __init__(self, *args, max_punktow=None, **kwargs):
        super().__init__(*args, **kwargs)
        self.max_punktow = max_punktow
        if max_punktow is not None:
            self.fields['punkty'].widget.attrs['max'] = str(max_punktow)

    def clean_punkty(self):
        punkty = self.cleaned_data.get('punkty')
        if punkty is not None:
            if punkty < 0:
                raise forms.ValidationError('Punkty nie mogą być ujemne.')
            if self.max_punktow is not None and punkty > self.max_punktow:
                raise forms.ValidationError(f'Maksymalna liczba punktów to {self.max_punktow}.')
        return punkty