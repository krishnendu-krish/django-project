from django.urls import path
from django.contrib.auth import views as auth_views
from . import views

urlpatterns = [

    # AUTHENTICATION

    path('', views.user_login, name='login'),
    path('login/', views.user_login, name='login'),
    path('logout/', views.user_logout, name='logout'),

    # REGISTRATION
  
    path('student/register/', views.student_register, name='student_register'),
    path('teacher/register/', views.teacher_register, name='teacher_register'),

    # DASHBOARDS

    path('student/dashboard/', views.student_dashboard, name='student_dashboard'),
    path('teacher/dashboard/', views.teacher_dashboard, name='teacher_dashboard'),

# STUDENT FEATURES

path('profile/', views.student_profile, name='student_profile'),

#Edit profile 

path('profile/edit/', views.edit_student_profile, name='edit_student_profile'),

path('courses/', views.course_list, name='course_list'),

    # TEACHER FEATURES

    path('students/', views.student_list, name='student_list'),

    path('assign/<int:student_id>/<int:course_id>/',
         views.assign_course,
         name='assign_course'),

    path('edit-student/<int:id>/',
         views.edit_student,
         name='edit_student'),

    path('course/edit/<int:course_id>/',
         views.edit_course,
         name='edit_course'),

    path('course/add/',
         views.add_course,
         name='add_course'),

    #  COURSE DETAIL 

    path('course/<int:course_id>/',
         views.course_detail,
         name='course_detail'),
    path('delete-course/<int:course_id>/', 
         views.delete_course, name='delete_course'),
         
    # FORGOT PASSWORD 

    path('password-reset/',
         auth_views.PasswordResetView.as_view(
             template_name='accounts/password_reset.html'
         ),
         name='password_reset'),

    path('password-reset/done/',
         auth_views.PasswordResetDoneView.as_view(
             template_name='accounts/password_reset_done.html'
         ),
         name='password_reset_done'),

    path('reset/<uidb64>/<token>/',
         auth_views.PasswordResetConfirmView.as_view(
             template_name='accounts/password_reset_confirm.html'
         ),
         name='password_reset_confirm'),

    path('reset/done/',
         auth_views.PasswordResetCompleteView.as_view(
             template_name='accounts/password_reset_complete.html'
         ),
         name='password_reset_complete'),
         
]