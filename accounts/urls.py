from django.contrib.auth.views import LoginView, LogoutView
from django.urls import path

from accounts.views import MemberDashboardView, RegisterView, CustomUserEditView

urlpatterns = [
    path('register/', RegisterView.as_view(), name='register'),
    path(
        'login/',
        LoginView.as_view(template_name='accounts/login.html'),
        name='login',
    ),
    path('logout/', LogoutView.as_view(), name='logout'),
    path('dashboard/', MemberDashboardView.as_view(), name='member-dashboard'),
    path('profile/edit/', CustomUserEditView.as_view(), name='profile-edit'),
]