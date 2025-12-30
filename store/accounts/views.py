from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login, logout, update_session_auth_hash
from django.contrib.auth.mixins import LoginRequiredMixin
from django.views import View
from .forms import UserLoginForm, UserRegistrationForm, VerifyCodeForm, UserUpdateForm, ProfileUpdateForm, CustomPasswordChangeForm
import random
from utils import send_otp_code
from django.contrib import messages
from django.urls import reverse_lazy
from .models import OtpCode,User, Profile


class UserLoginView (View):

    template_name = 'accounts/login.html'
    form_class = UserLoginForm

    def get(self, request):
        form = self.form_class()
        return render(request, self.template_name, {'form': form})

    def post(self, request):
        form = self.form_class(request.POST)
        if form.is_valid():
            cd = form.cleaned_data
            user = authenticate(request, username=cd['phone_number'], password=cd['password'])
            if user is not None:
                login(request, user)
                messages.success(request, 'You logged in successfully :)', 'success')
                return redirect(reverse_lazy('home:home'))

            else:
                messages.error(request, 'Username or Password is wrong :(', 'danger')

        return render(request, self.template_name, {'form': form})


class UserRegisterView (View):

    form_class = UserRegistrationForm
    template_name = 'accounts/register.html'

    def  get(self, request):
        form = self.form_class()
        return render(request, self.template_name , {'form':form})

    def post(self, request):
        form = self.form_class(request.POST)
        if form .is_valid():
            random_code = random.randint(1000, 9999)
            send_otp_code(form.cleaned_data['phone_number'], random_code)
            OtpCode.objects.create(phone_number = form.cleaned_data['phone_number'], code = random_code)
            request.session['user_registration_info'] = {
                'phone_number': str(form.cleaned_data['phone_number']),
                'email' : form.cleaned_data['email'],
                'username' : form.cleaned_data['username'],
                'password' :form.cleaned_data['password']
            }
            messages.success(request, 'we sent you a code . ', 'success')
            return redirect('accounts:verify_code')
        return render(request, self.template_name, {'form':form})


class UserRegisterVerifyCodeView(View):

    form_class = VerifyCodeForm
    def get(self, request):
        form = self.form_class()
        return render (request, 'accounts/verify.html', {'form':form})

    def post(self, request):
        user_session = request.session['user_registration_info']
        code_instance = OtpCode.objects.get(phone_number=user_session['phone_number'])
        form = self.form_class(request.POST)
        if form.is_valid():
            cd = form.cleaned_data
            if cd['code']== code_instance.code:
                User.objects.create_user(phone_number=user_session['phone_number'], username=user_session['username'], email=user_session['email'],
                                        password=user_session['password'])
                code_instance.delete()
                messages.success(request, ' you registred. ', 'success')
                return redirect ('home:home')
            else:
                messages.error(request, 'this code is wrong.', 'danger')
                return redirect ('accounts:verify_code')



class UserLogoutView (LoginRequiredMixin, View):

    def get(self, request, *args, **kwargs):
        logout(request)
        messages.success(request, 'your logedout successfully .', 'success')
        return redirect('home:home')

class UserProfileView(LoginRequiredMixin, View):
    def get(self, request):
        user = request.user
        profile, created = Profile.objects.get_or_create(user=user)
        favorites = user.profile.favorites.all()
        # Number of days remaining on subscription
        remaining_days = 0
        if hasattr(user, 'subscription'):
            remaining_days = user.subscription.remaining_days()

        return render(request, 'accounts/profile.html', {
            'user': user,
            'profile': profile,
            'favorites': favorites,
            'remaining_days': remaining_days
        })



class EditProfileView(LoginRequiredMixin, View):
    def get(self, request):
        user = request.user
        profile, created = Profile.objects.get_or_create(user=user)
        user_form = UserUpdateForm(instance=user)
        profile_form = ProfileUpdateForm(instance=profile)
        return render(request, 'accounts/editprofile.html', {
            'user_form': user_form,
            'profile_form': profile_form
        })

    def post(self, request):
        user = request.user
        profile, created = Profile.objects.get_or_create(user=user)
        user_form = UserUpdateForm(request.POST, instance=user)
        profile_form = ProfileUpdateForm(request.POST, instance=profile)
        if user_form.is_valid() and profile_form.is_valid():
            user_form.save()
            profile_form.save()
            messages.success(request, 'Profile updated successfully!', 'success')
            return redirect('accounts:profile')
        return render(request, 'accounts/editprofile.html', {
            'user_form': user_form,
            'profile_form': profile_form
        })

class ChangePasswordView(LoginRequiredMixin, View):
    def get(self, request):
        form = CustomPasswordChangeForm(request.user)
        return render(request, 'accounts/changepassword.html', {'form': form})

    def post(self, request):
        form = CustomPasswordChangeForm(request.user, request.POST)
        if form.is_valid():
            user = form.save()
            update_session_auth_hash(request, user)
            messages.success(request, 'Password changed successfully!', 'success')
            return redirect('accounts:profile')
        return render(request, 'accounts/changepassword.html', {'form': form})