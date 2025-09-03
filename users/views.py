from django.shortcuts import render
# users/views.py
from django.contrib.auth.views import LoginView, LogoutView
from django.views.generic import CreateView, FormView
from django.contrib.auth.forms import UserCreationForm
from django.urls import reverse_lazy
from django.contrib.auth.mixins import LoginRequiredMixin
from django.views.generic import TemplateView
from django.contrib.auth import login
from .forms import SignUpForm

class UserLoginView(LoginView):
    template_name = "users/login.html"      # свой шаблон
    redirect_authenticated_user = True      # если уже вошёл — на домашнюю

class UserLogoutView(LogoutView):
    # шаблон не обязателен — уходим по LOGOUT_REDIRECT_URL
    pass

class SignUpView(FormView):
    template_name = "users/signup.html"
    form_class = SignUpForm

    def form_valid(self, form):
        user = form.save()
        login(self.request, user)
        next_url = self.request.POST.get("next") or self.request.GET.get("next")
        return redirect(next_url or "cars_index")

class ProfileView(LoginRequiredMixin, TemplateView):
    template_name = "users/profile.html"
    login_url = "login"     # чтобы неавторизованного отправляло на логин с ?next=
# Create your views here.
