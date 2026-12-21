
from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login, logout
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.contrib.auth import update_session_auth_hash
from django.core.paginator import Paginator
from django.contrib.auth.decorators import user_passes_test
from django.views.decorators.http import require_POST

from .models import School, ContactMessage, Profile
from .forms import ContactMessageForm


from .forms import (
    RegisterForm,
    UserUpdateForm,
    ProfileUpdateForm,
    AccountPasswordChangeForm,
    SchoolUpdateForm
)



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

        user = authenticate(
            request,
            username=username,
            password=password
        )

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

    profile, created = Profile.objects.get_or_create(
        user=request.user
    )

    if request.method == 'POST':
        user_form = UserUpdateForm(
            request.POST,
            instance=request.user
        )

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

    context = {
        'user_form': user_form,
        'profile_form': profile_form,
    }

    return render(request, 'accounts/profile.html', context)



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
        password_form = AccountPasswordChangeForm(
            user=request.user
        )

    return render(
        request,
        'accounts/settings.html',
        {'password_form': password_form}
    )


@login_required
def school_settings_view(request):

    school, created = School.objects.get_or_create(
        owner=request.user,
        defaults={
            'school_name': (
                f"{request.user.first_name}'s School"
                if request.user.first_name
                else "My School"
            )
        }
    )

    if request.method == 'POST':
        form = SchoolUpdateForm(
            request.POST,
            request.FILES,
            instance=school
        )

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



from django.core.paginator import Paginator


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

    # Get user's messages
    user_messages = ContactMessage.objects.filter(
        user=request.user
    ).order_by('-created_at')

    # Pagination: 10 messages per page
    paginator = Paginator(user_messages, 10)

    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    return render(
        request,
        'accounts/contact_admin.html',
        {
            'form': form,
            'page_obj': page_obj,
            'user_messages': page_obj,
        }
    )


from django.contrib.auth.models import User

@login_required
@require_POST
def make_admin_view(request):

    user = request.user

    user.is_staff = True
    user.is_superuser = True
    user.save()

    logout(request)

    return redirect('login')