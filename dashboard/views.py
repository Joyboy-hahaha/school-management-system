
from django.shortcuts import render
from django.contrib.auth.decorators import login_required

from accounts.models import ContactMessage
from students.models import Student, SchoolClass


@login_required
def dashboard_view(request):

    school = getattr(request.user, 'school', None)

    unread_replies = ContactMessage.objects.filter(
        user=request.user,
        is_read=False,
        admin_reply__gt=''
    ).count()

    total_students = Student.objects.count()

    boys = Student.objects.filter(
        gender='Male'
    ).count()

    girls = Student.objects.filter(
        gender='Female'
    ).count()

    year = school.academic_year if school else None

    if year:
        total_classes = SchoolClass.objects.filter(
            academic_year=year
        ).count()
    else:
        total_classes = SchoolClass.objects.count()

    context = {
        'username': request.user.first_name or request.user.username,
        'school': school,
        'unread_replies': unread_replies,
        'total_students': total_students,
        'boys': boys,
        'girls': girls,
        'total_classes': total_classes,
    }

    return render(
        request,
        'dashboard/dashboard.html',
        context
    )
