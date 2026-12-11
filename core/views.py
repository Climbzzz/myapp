from django.contrib.messages.views import SuccessMessageMixin
from django.contrib.auth.decorators import login_required
from django.core.exceptions import ValidationError
from django.db.models import Count, Q
from django.contrib import messages
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse_lazy
from django.views.generic import (
    CreateView,
    DeleteView,
    DetailView,
    ListView,
    UpdateView,
)
from django.views.decorators.http import require_http_methods

from .forms import (
    AnnouncementCreateForm,
    AnnouncementForm,
    AnnouncementMoveForm,
)
from .models import Announcement
from .services import (
    AnnouncementMoveError,
    create_announcement,
    move_announcement,
)

def home(request):
    announcements = Announcement.objects.select_related("category").order_by(
        "-created_at"
    )
    return render(
        request,
        "home.html",
        {
            "message": "Announcements and their categories",
            "announcements": announcements,
        },
    )

class AnnouncementListView(ListView):
    model = Announcement
    template_name = "announcements/list.html"
    context_object_name = "announcements"
    paginate_by = 5

    def get_queryset(self):
        queryset = Announcement.objects.select_related("category")
        search = self.request.GET.get("q", "").strip()[:100]
        category_id = self.request.GET.get("category", "").strip()

        if search:
            queryset = queryset.filter(
                Q(title__icontains=search) | Q(message__icontains=search)
            )
        if category_id.isdecimal():
            queryset = queryset.filter(category_id=int(category_id))
        elif category_id:
            queryset = queryset.none()

        return queryset.order_by("-created_at", "-pk")

    def get_context_data(self, **kwargs):
        from .models import Category

        context = super().get_context_data(**kwargs)
        context["categories"] = Category.objects.order_by("name")
        context["category_counts"] = (
            Category.objects.annotate(
                announcement_count=Count("announcements")
            )
            .order_by("name")
        )
        context["current_search"] = self.request.GET.get("q", "").strip()[:100]
        context["current_category"] = self.request.GET.get(
            "category", ""
        ).strip()
        return context


class AnnouncementDetailView(DetailView):
    model = Announcement
    template_name = "announcements/detail.html"
    context_object_name = "announcement"

    def get_queryset(self):
        return Announcement.objects.select_related("category")


class AnnouncementCreateView(SuccessMessageMixin, CreateView):
    model = Announcement
    form_class = AnnouncementForm
    template_name = "announcements/form.html"
    success_url = reverse_lazy("announcement-list")
    success_message = "Announcement created successfully."


class AnnouncementUpdateView(SuccessMessageMixin, UpdateView):
    model = Announcement
    form_class = AnnouncementForm
    template_name = "announcements/form.html"
    success_url = reverse_lazy("announcement-list")
    success_message = "Announcement updated successfully."


class AnnouncementDeleteView(DeleteView):
    model = Announcement
    template_name = "announcements/confirm_delete.html"
    success_url = reverse_lazy("announcement-list")


def announcement_move(request, pk):
    announcement = get_object_or_404(
        Announcement.objects.select_related("category"),
        pk=pk,
    )
    if request.method == "POST":
        form = AnnouncementMoveForm(request.POST)
        if form.is_valid():
            try:
                move_announcement(
                    announcement.pk,
                    form.cleaned_data["destination_category"].pk,
                )
            except AnnouncementMoveError as exc:
                form.add_error("destination_category", str(exc))
            else:
                messages.success(request, "Announcement moved successfully.")
                return redirect("announcement-detail", pk=announcement.pk)
    else:
        form = AnnouncementMoveForm()
    return render(
        request,
        "announcements/move.html",
        {"announcement": announcement, "form": form},
    )


@require_http_methods(["GET", "POST"])
@login_required
def announcement_create_service(request):
    form = AnnouncementCreateForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        try:
            create_announcement(
                category_id=form.cleaned_data["category"].pk,
                title=form.cleaned_data["title"],
                message=form.cleaned_data["message"],
            )
        except ValidationError as exc:
            for message in exc.messages:
                form.add_error(None, message)
        else:
            return redirect("announcement-list")
    return render(
        request,
        "core/announcement_form.html",
        {"form": form},
    )
