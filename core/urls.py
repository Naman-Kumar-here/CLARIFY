# THIS URLS FILE IS CREATED MANUALLY

from django.urls import path
from . import views

# GIVING NAME IS IMPORTANT BCZ WITH THE NAME ,WE CAN USE IT DIRECTLY IN HTML PAGE INSTEAD OF HARDCODED URL 
# EX:- {% url 'register' %}

urlpatterns = [
    path('',views.home,name='home'),
    path('register/',views.register_view,name='register'),
    path('login/',views.login_view,name='login'),
    path('logout/',views.logout_view,name='logout'),
    path('student_dashboard/',views.student_dash,name='student_dashboard'),
    path('teacher_dashboard/',views.teacher_dash,name='teacher_dashboard'),
    path('create_question/',views.create_question,name="create_question"),
    path('my_questions/',views.my_questions,name="my_questions"),
    path('my_answers/',views.my_answers,name="my_answers"),
    path('question/<int:question_id>/',views.question_detail,name="question_detail"),
    path("accept_answer/<int:answer_id>/",views.accept_answer,name='accept_answer'),
    path('edit_question/<int:question_id>/',views.edit_question,name="edit_question"),
    path("delete_question/<int:question_id>/",views.delete_question,name="delete_question"),
    path('edit_answer/<int:answer_id>/',views.edit_answer,name="edit_answer"),
    path('delete_answer/<int:answer_id>/',views.delete_answer,name="delete_answer"),
    path('profile/<str:username>/',views.profile_views,name="profile"),
    path('edit-profile/',views.edit_profile,name='edit_profile'),
    path('teacher/create_slot/',views.create_teacher_slot,name='create_teacher_slot'),
    path('teacher/my-slots/',views.my_teacher_slots,name='my_teacher_slots'),
    path('teacher/edit-slots/<int:slot_id>/',views.edit_slots,name='edit_slots'),
    path('teacher/delete-slots/<int:slot_id>/',views.delete_slots,name="delete_slots"),
]
