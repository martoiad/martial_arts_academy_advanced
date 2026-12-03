from django.contrib.auth.mixins import PermissionRequiredMixin
from django.urls import reverse_lazy
from django.views.generic import (
    ListView,
    DetailView,
    CreateView,
    UpdateView,
    DeleteView,
)

from martial_arts.forms import MartialArtCreateForm, MartialArtEditForm
from martial_arts.models import MartialArt


class MartialArtListView(ListView):
    model = MartialArt


class MartialArtDetailView(DetailView):
    model = MartialArt


class MartialArtCreateView(PermissionRequiredMixin, CreateView):
    model = MartialArt
    form_class = MartialArtCreateForm
    success_url = reverse_lazy('martial-art-list')
    permission_required = 'martial_arts.add_martialart'

    def form_valid(self, form):
        form.instance.owner = self.request.user
        return super().form_valid(form)


class MartialArtUpdateView(PermissionRequiredMixin, UpdateView):
    model = MartialArt
    form_class = MartialArtEditForm
    success_url = reverse_lazy('martial-art-list')
    permission_required = 'martial_arts.change_martialart'

    def get_queryset(self):
        queryset = super().get_queryset()

        if self.request.user.is_superuser:
            return queryset

        return queryset.filter(owner=self.request.user)


class MartialArtDeleteView(PermissionRequiredMixin, DeleteView):
    model = MartialArt
    success_url = reverse_lazy('martial-art-list')
    permission_required = 'martial_arts.delete_martialart'

    def get_queryset(self):
        queryset = super().get_queryset()

        queryset = queryset.filter(
            training_sessions__isnull=True,
            curriculumitem__isnull=True,
        )

        if self.request.user.is_superuser:
            return queryset

        return queryset.filter(owner=self.request.user)