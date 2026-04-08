from django import forms
from django.core.validators import RegexValidator
from .models import Buyer

KENYA_COUNTIES = [
    ('', 'Select County'),
    ('Baringo', 'Baringo'), ('Bomet', 'Bomet'), ('Bungoma', 'Bungoma'),
    ('Busia', 'Busia'), ('Elgeyo Marakwet', 'Elgeyo Marakwet'), ('Embu', 'Embu'),
    ('Garissa', 'Garissa'), ('Homa Bay', 'Homa Bay'), ('Isiolo', 'Isiolo'),
    ('Kajiado', 'Kajiado'), ('Kakamega', 'Kakamega'), ('Kericho', 'Kericho'),
    ('Kiambu', 'Kiambu'), ('Kilifi', 'Kilifi'), ('Kirinyaga', 'Kirinyaga'),
    ('Kisii', 'Kisii'), ('Kisumu', 'Kisumu'), ('Kitui', 'Kitui'),
    ('Kwale', 'Kwale'), ('Laikipia', 'Laikipia'), ('Lamu', 'Lamu'),
    ('Machakos', 'Machakos'), ('Makueni', 'Makueni'), ('Mandera', 'Mandera'),
    ('Marsabit', 'Marsabit'), ('Meru', 'Meru'), ('Migori', 'Migori'),
    ('Mombasa', 'Mombasa'), ("Murang'a", "Murang'a"), ('Nairobi', 'Nairobi'),
    ('Nakuru', 'Nakuru'), ('Nandi', 'Nandi'), ('Narok', 'Narok'),
    ('Nyamira', 'Nyamira'), ('Nyandarua', 'Nyandarua'), ('Nyeri', 'Nyeri'),
    ('Samburu', 'Samburu'), ('Siaya', 'Siaya'), ('Taita Taveta', 'Taita Taveta'),
    ('Tana River', 'Tana River'), ('Tharaka Nithi', 'Tharaka Nithi'),
    ('Trans Nzoia', 'Trans Nzoia'), ('Turkana', 'Turkana'), ('Uasin Gishu', 'Uasin Gishu'),
    ('Vihiga', 'Vihiga'), ('Wajir', 'Wajir'), ('West Pokot', 'West Pokot'),
]


class LoginForm(forms.Form):
    id_number = forms.CharField(
        max_length=8,
        label='National ID Number',
        widget=forms.TextInput(attrs={
            'placeholder': 'e.g. 12345678',
            'autocomplete': 'username',
        }),
        validators=[RegexValidator(r'^\d{7,8}$', 'Enter a valid 7–8 digit National ID')]
    )
    password = forms.CharField(
        widget=forms.PasswordInput(attrs={
            'placeholder': 'Enter your password',
            'autocomplete': 'current-password',
        })
    )


class BuyerRegistrationForm(forms.ModelForm):
    password = forms.CharField(
        label='Password',
        widget=forms.PasswordInput(attrs={'placeholder': 'Create a strong password'}),
        min_length=8,
    )
    confirm_password = forms.CharField(
        label='Confirm Password',
        widget=forms.PasswordInput(attrs={'placeholder': 'Repeat your password'}),
    )
    county = forms.ChoiceField(choices=KENYA_COUNTIES, required=True)
    agree_terms = forms.BooleanField(
        required=True,
        label='I confirm I am a Kenyan citizen and agree to the Terms & Conditions'
    )

    class Meta:
        model = Buyer
        fields = ['id_number', 'full_name', 'phone_number', 'email', 'county']
        widgets = {
            'id_number': forms.TextInput(attrs={'placeholder': 'National ID (7–8 digits)'}),
            'full_name': forms.TextInput(attrs={'placeholder': 'As on your National ID'}),
            'phone_number': forms.TextInput(attrs={'placeholder': '0712 345 678 or +254712345678'}),
            'email': forms.EmailInput(attrs={'placeholder': 'your@email.com (optional)'}),
        }

    def clean(self):
        cleaned = super().clean()
        pw = cleaned.get('password')
        cpw = cleaned.get('confirm_password')
        if pw and cpw and pw != cpw:
            raise forms.ValidationError('Passwords do not match.')
        return cleaned

    def save(self, commit=True):
        user = super().save(commit=False)
        user.set_password(self.cleaned_data['password'])
        if commit:
            user.save()
        return user


class BidForm(forms.Form):
    amount = forms.DecimalField(
        max_digits=12,
        decimal_places=2,
        label='Your Bid (KES)',
        widget=forms.NumberInput(attrs={'step': '1000', 'placeholder': 'Enter bid amount'})
    )
