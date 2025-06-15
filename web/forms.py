from django import forms
from django.contrib.auth import get_user_model
from django.contrib.auth.password_validation import validate_password


class CheckoutForm(forms.Form):
    shipping_name = forms.CharField(max_length=120)
    shipping_phone = forms.CharField(max_length=24, required=False, label="Phone number")
    shipping_line1 = forms.CharField(max_length=200)
    shipping_line2 = forms.CharField(max_length=200, required=False)
    shipping_city = forms.CharField(max_length=120)
    shipping_state = forms.CharField(max_length=120, required=False)
    shipping_postal_code = forms.CharField(max_length=40)
    shipping_country = forms.CharField(max_length=120, label="Country")
    notes = forms.CharField(
        required=False,
        label="Additional note",
        widget=forms.Textarea(attrs={"rows": 3}),
    )


class LoginForm(forms.Form):
    email = forms.EmailField(widget=forms.EmailInput(attrs={"autocomplete": "email"}))
    password = forms.CharField(
        widget=forms.PasswordInput(attrs={"autocomplete": "current-password"})
    )


class RegisterForm(forms.Form):
    full_name = forms.CharField(max_length=150)
    email = forms.EmailField(widget=forms.EmailInput(attrs={"autocomplete": "email"}))
    password1 = forms.CharField(
        widget=forms.PasswordInput(attrs={"autocomplete": "new-password"})
    )
    password2 = forms.CharField(
        widget=forms.PasswordInput(attrs={"autocomplete": "new-password"})
    )

    def clean_email(self):
        email = self.cleaned_data["email"].lower().strip()
        User = get_user_model()
        if User.objects.filter(email__iexact=email).exists():
            raise forms.ValidationError("An account already exists with this email.")
        return email

    def clean(self):
        cleaned = super().clean()
        password1 = cleaned.get("password1")
        password2 = cleaned.get("password2")
        if password1 and password2 and password1 != password2:
            self.add_error("password2", "Passwords do not match.")
        if password1:
            validate_password(password1)
        return cleaned
