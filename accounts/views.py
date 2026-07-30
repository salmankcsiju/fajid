from django.shortcuts import render, redirect
from django.contrib.auth import login, logout, authenticate
from django.views import View
from django.contrib import messages
from django.urls import reverse
from django.contrib.auth.mixins import LoginRequiredMixin
from accounts.forms import AdminLoginForm, AdminProfileForm
from accounts.mixins import AdminRequiredMixin
from activity_logs.utils import log_activity

class LoginView(View):
    template_name = 'accounts/login.html'

    def get(self, request):
        if request.user.is_authenticated:
            if request.user.is_staff or request.user.is_superuser:
                return redirect('dashboard:index')
        form = AdminLoginForm()
        return render(request, self.template_name, {'form': form})

    def post(self, request):
        if request.user.is_authenticated and (request.user.is_staff or request.user.is_superuser):
            return redirect('dashboard:index')
            
        form = AdminLoginForm(request, data=request.POST)
        if form.is_valid():
            user = form.get_user()
            if not (user.is_staff or user.is_superuser):
                messages.error(request, "Access Denied: Only administrators can log in. Employee access is disabled.")
                return render(request, self.template_name, {'form': form})

            login(request, user)
            
            # Session expiration configuration
            remember_me = form.cleaned_data.get('remember_me')
            if remember_me:
                # 30 days session expiry
                request.session.set_expiry(2592000)
            else:
                # Expire on browser close
                request.session.set_expiry(0)

            log_activity(
                user=user,
                action_type='LOGIN',
                object_type='User',
                object_id=user.id,
                object_repr=user.username,
                description=f"Administrator '{user.username}' logged in successfully.",
                request=request
            )

            messages.success(request, f"Welcome back, {user.get_full_name() or user.username}!")
            next_url = request.GET.get('next')
            if next_url:
                return redirect(next_url)
            return redirect('dashboard:index')
        else:
            messages.error(request, "Invalid username or password. Please check your credentials and try again.")
            return render(request, self.template_name, {'form': form})

class LogoutView(View):
    def get(self, request):
        return self.post(request)

    def post(self, request):
        if request.user.is_authenticated:
            log_activity(
                user=request.user,
                action_type='LOGOUT',
                object_type='User',
                object_id=request.user.id,
                object_repr=request.user.username,
                description=f"Administrator '{request.user.username}' logged out.",
                request=request
            )
            logout(request)
            messages.info(request, "You have been successfully logged out.")
        return redirect('accounts:login')

class AdminProfileView(AdminRequiredMixin, View):
    template_name = 'accounts/profile.html'

    def get(self, request):
        form = AdminProfileForm(instance=request.user)
        return render(request, self.template_name, {'form': form})

    def post(self, request):
        form = AdminProfileForm(request.POST, instance=request.user)
        if form.is_valid():
            form.save()
            log_activity(
                user=request.user,
                action_type='UPDATE',
                object_type='User',
                object_id=request.user.id,
                object_repr=request.user.username,
                description=f"Updated administrator profile for '{request.user.username}'.",
                request=request
            )
            messages.success(request, "Administrator profile updated successfully!")
            return redirect('accounts:profile')
        return render(request, self.template_name, {'form': form})
