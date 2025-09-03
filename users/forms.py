from django import forms
from django.contrib.auth import get_user_model
from django.contrib.auth.forms import UserCreationForm

User = get_user_model()

class SignUpForm(UserCreationForm):
    email = forms.EmailField(
        label="E-mail",
        required=True,
        help_text="Укажите действующий e-mail (будет использоваться для входа и восстановления пароля)."
    )

    class Meta(UserCreationForm.Meta):
        model = User
        fields = ("username", "email")  # пароли берутся из базового UserCreationForm

    # e-mail обязателен и уникален (без учёта регистра)
    def clean_email(self):
        email = (self.cleaned_data.get("email") or "").strip()
        if not email:
            raise forms.ValidationError("Укажите e-mail.")
        if User.objects.filter(email__iexact=email).exists():
            raise forms.ValidationError("Пользователь с таким e-mail уже зарегистрирован.")
        return email

    # записываем e-mail в пользователя (UserCreationForm сам хэширует пароль)
    def save(self, commit=True):
        user = super().save(commit=False)
        user.email = self.cleaned_data["email"]
        if commit:
            user.save()
        return user
