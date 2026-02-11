from django.urls import path
from . import views
urlpatterns = [
    path('', views.home, name='home'),
    path('login/', views.login_view, name='login'),
    path('admin-dashboard/', views.admin_dashboard, name='admin_dashboard'),
    path('approve/<int:id>/', views.approve_user, name='approve_user'),
    path('disapprove/<int:id>/', views.disapprove_user, name='disapprove_user'),
    path('logout/', views.logout_view, name='logout'),
    path('teacher-signup/', views.teacher_signup, name='teacher_signup'),
    path('student-signup/', views.student_signup, name='student_signup'),
    path('check-username/', views.check_username, name='check_username'),
    path('check-phone/', views.check_phone, name='check_phone'),
    path('check-email/', views.check_email, name='check_email'),
    path('teacher-dashboard/', views.teacher_dashboard, name='teacher_dashboard'),
    path('student-dashboard/', views.student_dashboard, name='student_dashboard'),
    path('reset_password/', views.reset_password, name='reset_password'),

]


