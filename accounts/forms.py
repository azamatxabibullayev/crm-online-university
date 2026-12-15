from django import forms
from django.contrib.auth.forms import AuthenticationForm

from .models import User


class EmailAuthenticationForm(AuthenticationForm):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['username'].widget = forms.EmailInput(
            attrs={'autocomplete': 'username', 'inputmode': 'email', 'autofocus': True},
        )
        self.fields['password'].widget.attrs['autocomplete'] = 'current-password'

    def clean_username(self):
        return self.cleaned_data['username'].lower()


class ProfileForm(forms.ModelForm):
    class Meta:
        model = User
        fields = ('first_name', 'last_name', 'phone', 'avatar')

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.previous_avatar = self.instance.avatar.name
        self.fields['phone'].widget = forms.TextInput(attrs={'type': 'tel', 'inputmode': 'tel', 'autocomplete': 'tel'})

    def save(self, commit=True):
        user = super().save(commit)
        if commit and self.previous_avatar and self.previous_avatar != user.avatar.name:
            user.avatar.storage.delete(self.previous_avatar)
        return user
