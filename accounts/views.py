from django.contrib.auth.mixins import LoginRequiredMixin
from django.urls import reverse_lazy
from django.views.generic import CreateView, TemplateView, UpdateView

from accounts.forms import CustomUserCreationForm, CustomUserEditForm


class RegisterView(CreateView):
    form_class = CustomUserCreationForm
    template_name = 'accounts/register.html'
    success_url = reverse_lazy('login')


class MemberDashboardView(LoginRequiredMixin, TemplateView):
    template_name = 'accounts/dashboard.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)

        context['joined_sessions'] = (
            self.request.user.attended_training_sessions
            .all()
            .order_by('date', 'start_time')
        )

        context['is_instructor'] = (
            self.request.user.groups.filter(name='Instructors').exists()
        )

        context['teaching_sessions'] = (
            self.request.user.instructed_sessions
            .all()
            .order_by('date', 'start_time')
        )

        return context


class CustomUserEditView(LoginRequiredMixin, UpdateView):
    form_class = CustomUserEditForm
    template_name = 'accounts/profile_edit.html'
    success_url = reverse_lazy('member-dashboard')

    def get_object(self, queryset=None):
        return self.request.user