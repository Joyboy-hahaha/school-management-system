
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.contrib.auth.decorators import login_required

from .models import Student, SchoolClass
from .algorithm import (
    merge_sort_students,
    insertion_sort_students,
    linear_search_students
)

from .forms import StudentForm
from django.db.models import Q



@login_required
def add_student_view(request):

    school = getattr(request.user, 'school', None)
    year = school.academic_year if school else None

    if request.method == 'POST':
        form = StudentForm(request.POST, request.FILES)

        if form.is_valid():
            student = form.save()

            messages.success(
                request,
                f'{student.first_name} {student.last_name} '
                f'was registered successfully! '
                f'Admission Number: {student.admission_number}'
            )

            return redirect('add_student')

        else:
            messages.error(
                request,
                'Student registration failed. Please correct the errors below.'
            )

    else:
        form = StudentForm()

    return render(
        request,
        'students/add_student.html',
        {'form': form}
    )




@login_required
def student_records_view(request):

    students = list(Student.objects.all())

    sort_by = request.GET.get('sort', 'name')

    if sort_by == 'roll':
        students = insertion_sort_students(students)
    else:
        students = merge_sort_students(students)

    return render(
        request,
        'students/student_records.html',
        {
            'students': students,
            'sort_by': sort_by,
        }
    )


@login_required
def student_detail_view(request, student_id):

    student = get_object_or_404(Student, id=student_id)

    return render(
        request,
        'students/student_detail.html',
        {'student': student}
    )


@login_required
def edit_student_view(request, student_id):
    student = get_object_or_404(Student, id=student_id)

    if request.method == 'POST':
        old_photo = student.profile_picture
        new_photo = request.FILES.get('profile_picture')
        remove_photo = (
            request.POST.get('remove_profile_picture') == 'on'
        )

        form = StudentForm(
            request.POST,
            request.FILES,
            instance=student
        )

        if form.is_valid():
            updated_student = form.save(commit=False)

            if remove_photo and not new_photo:
                updated_student.profile_picture = None

            updated_student.save()

            if old_photo and (new_photo or remove_photo):
                old_photo.delete(save=False)

            messages.success(
                request,
                f'{student.first_name} {student.last_name} '
                f'was updated successfully.'
            )

            return redirect(
                'student_detail',
                student_id=student.id
            )

        else:
            messages.error(
                request,
                'Unable to update student. Please correct the errors.'
            )

    else:
        form = StudentForm(instance=student)

    return render(request, 'students/edit_student.html', {
        'form': form,
        'student': student
    })


@login_required
def delete_student_view(request, student_id):
    student = get_object_or_404(Student, id=student_id)

    if request.method == 'POST':
        student_name = f'{student.first_name} {student.last_name}'

        if student.profile_picture:
            student.profile_picture.delete(save=False)

        student.delete()

        messages.success(
            request,
            f'{student_name} was deleted successfully.'
        )

        return redirect('student_records')

    return render(request, 'students/delete_student.html', {
        'student': student
    })




@login_required
def classes_view(request):
    search_query = request.GET.get('q', '').strip()

    classes = list(SchoolClass.objects.all())

    class_order = {
        'Nursery': 0,
        'LKG': 1,
        'UKG': 2,
    }

    classes.sort(
        key=lambda school_class: (
            class_order.get(
                school_class.name,
                int(school_class.name) + 2
                if school_class.name.isdigit()
                else 99
            ),
            school_class.section
        )
    )

    if search_query:
        classes = [
            school_class for school_class in classes
            if search_query.lower() in school_class.name.lower()
            or search_query.lower() in school_class.section.lower()
            or search_query.lower() in school_class.academic_year.lower()
        ]

    selected_class_id = request.GET.get('class')
    selected_class = None

    if selected_class_id:
        selected_class = SchoolClass.objects.filter(
            id=selected_class_id
        ).first()

    all_students = list(Student.objects.all())

    if selected_class:
        all_students = [
            student for student in all_students
            if student.class_assigned_id == selected_class.id
        ]

    if search_query:
        students = linear_search_students(
            all_students,
            search_query
        )
    else:
        students = all_students

    sort_by = request.GET.get('sort', 'name')

    if sort_by == 'roll':
        students = insertion_sort_students(students)
    else:
        students = merge_sort_students(students)

    return render(request, 'students/classes.html', {
        'classes': classes,
        'selected_class': selected_class,
        'students': students,
        'sort_by': sort_by,
        'search_query': search_query,
    })
