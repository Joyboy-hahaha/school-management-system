
from django.urls import path
from . import views

urlpatterns = [
    path('', views.student_records_view, name='student_records'),
    path('classes/', views.classes_view, name='classes'),
    path('add/', views.add_student_view, name='add_student'),

    path(
        '<int:student_id>/edit/',
        views.edit_student_view,
        name='edit_student'
    ),

    path(
        '<int:student_id>/delete/',
        views.delete_student_view,
        name='delete_student'
    ),

    path(
        '<int:student_id>/',
        views.student_detail_view,
        name='student_detail'
    ),
]
