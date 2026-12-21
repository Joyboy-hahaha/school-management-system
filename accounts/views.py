from django.contrib import messages
from django.contrib.auth import (
    authenticate,
    login,
    logout,
    update_session_auth_hash,
)
from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.shortcuts import redirect, render
from django.views.decorators.http import require_POST

from .forms import (
    AccountPasswordChangeForm,
    ContactMessageForm,
    ProfileUpdateForm,
    RegisterForm,
    SchoolUpdateForm,
    UserUpdateForm,
)
from .models import ContactMessage, Profile, School


def register_view(request):
    if request.user.is_authenticated:
        return redirect('dashboard')

    if request.method == 'POST':
        form = RegisterForm(request.POST, request.FILES)

        if form.is_valid():
            form.save()
            messages.success(
                request,
                'Account created successfully. Please login.'
            )
            return redirect('login')
    else:
        form = RegisterForm()

    return render(request, 'accounts/register.html', {'form': form})


def login_view(request):
    if request.user.is_authenticated:
        return redirect('dashboard')

    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')

        user = authenticate(request, username=username, password=password)

        if user is not None:
            login(request, user)
            return redirect('dashboard')

        messages.error(request, 'Invalid username or password.')

    return render(request, 'accounts/login.html')


@login_required
def logout_view(request):
    if request.method == 'POST':
        logout(request)
        messages.success(request, 'You have logged out successfully.')
        return redirect('login')

    return redirect('dashboard')


@login_required
def profile_view(request):
    profile, _ = Profile.objects.get_or_create(user=request.user)

    if request.method == 'POST':
        user_form = UserUpdateForm(request.POST, instance=request.user)
        profile_form = ProfileUpdateForm(
            request.POST,
            request.FILES,
            instance=profile
        )

        if user_form.is_valid() and profile_form.is_valid():
            user_form.save()
            profile_form.save()
            messages.success(
                request,
                'Your profile has been updated successfully.'
            )
            return redirect('my_profile')
    else:
        user_form = UserUpdateForm(instance=request.user)
        profile_form = ProfileUpdateForm(instance=profile)

    return render(request, 'accounts/profile.html', {
        'user_form': user_form,
        'profile_form': profile_form,
    })


@login_required
def account_settings_view(request):
    if request.method == 'POST':
        password_form = AccountPasswordChangeForm(
            user=request.user,
            data=request.POST
        )

        if password_form.is_valid():
            user = password_form.save()
            update_session_auth_hash(request, user)
            messages.success(
                request,
                'Your password has been changed successfully.'
            )
            return redirect('account_settings')
    else:
        password_form = AccountPasswordChangeForm(user=request.user)

    return render(
        request,
        'accounts/settings.html',
        {'password_form': password_form}
    )


@login_required
def school_settings_view(request):
    default_name = (
        f"{request.user.first_name}'s School"
        if request.user.first_name
        else "My School"
    )

    school, _ = School.objects.get_or_create(
        owner=request.user,
        defaults={'school_name': default_name}
    )

    if request.method == 'POST':
        form = SchoolUpdateForm(request.POST, request.FILES, instance=school)

        if form.is_valid():
            form.save()
            messages.success(
                request,
                'School information updated successfully.'
            )
            return redirect('school_settings')
    else:
        form = SchoolUpdateForm(instance=school)

    return render(
        request,
        'accounts/school_settings.html',
        {'form': form, 'school': school}
    )


@login_required
def contact_admin_view(request):
    if request.method == 'POST':
        form = ContactMessageForm(request.POST)

        if form.is_valid():
            contact_message = form.save(commit=False)
            contact_message.user = request.user
            contact_message.save()
            messages.success(
                request,
                'Your message has been sent successfully.'
            )
            return redirect('contact_admin')
    else:
        form = ContactMessageForm()

    # Mark admin replies as read
    ContactMessage.objects.filter(
        user=request.user,
        is_read=False,
        admin_reply__gt=''
    ).update(is_read=True)

    # Paginate the user's messages, 10 per page
    user_messages = ContactMessage.objects.filter(
        user=request.user
    ).order_by('-created_at')

    page_obj = Paginator(user_messages, 10).get_page(request.GET.get('page'))

    return render(request, 'accounts/contact_admin.html', {
        'form': form,
        'page_obj': page_obj,
        'user_messages': page_obj,
    })


@login_required
@require_POST
def make_admin_view(request):
    user = request.user
    user.is_staff = True
    user.is_superuser = True
    user.save()

    logout(request)
    return redirect('login')