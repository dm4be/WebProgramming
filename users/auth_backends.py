from django.contrib.auth.backends import ModelBackend
from django.contrib.auth import get_user_model
from django.core.exceptions import MultipleObjectsReturned

User = get_user_model()

class UsernameOrEmailBackend(ModelBackend):
    """
    Принимает в поле username либо имя пользователя, либо e-mail.
    Сначала пробуем username (без учёта регистра), потом e-mail.
    Если по e-mail найдено несколько пользователей — аутентификация отклоняется.
    """
    def authenticate(self, request, username=None, password=None, **kwargs):
        login = (username or kwargs.get("email") or "").strip()
        if not login or not password:
            return None

        user = None
        # 1) username (без учёта регистра)
        try:
            # USERNAME_FIELD может быть не "username" (на случай кастомной модели)
            field = User.USERNAME_FIELD
            user = User._default_manager.get(**{f"{field}__iexact": login})
        except User.DoesNotExist:
            user = None
        except MultipleObjectsReturned:
            return None

        # 2) если не нашли по username — ищем по email
        if user is None:
            try:
                user = User._default_manager.get(email__iexact=login)
            except (User.DoesNotExist, MultipleObjectsReturned):
                return None

        if user.check_password(password) and self.user_can_authenticate(user):
            return user
        return None
