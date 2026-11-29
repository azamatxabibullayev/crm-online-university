from django import forms

from .models import User


class ProfileForm(forms.ModelForm):
    class Meta:
        model = User
        fields = ('first_name', 'last_name', 'phone', 'avatar')

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.previous_avatar = self.instance.avatar.name

    def save(self, commit=True):
        user = super().save(commit)
        if commit and self.previous_avatar and self.previous_avatar != user.avatar.name:
            user.avatar.storage.delete(self.previous_avatar)
        return user
