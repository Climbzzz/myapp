from django.urls import path
from .views import (
    AnnouncementCreateView,
    AnnouncementDeleteView,
    AnnouncementDetailView,
    AnnouncementListView,
    AnnouncementUpdateView,
    announcement_create_service,
    announcement_move,
)

urlpatterns = [
    path("", AnnouncementListView.as_view(), name="announcement-list"),
    path("new/", AnnouncementCreateView.as_view(), name="announcement-create"),
    path("<int:pk>/", AnnouncementDetailView.as_view(), name="announcement-detail"),
    path("<int:pk>/edit/", AnnouncementUpdateView.as_view(), name="announcement-update"),
    path("<int:pk>/delete/", AnnouncementDeleteView.as_view(), name="announcement-delete"),
    path("<int:pk>/move/", announcement_move, name="announcement-move"),
    path(
        "new-service/",
        announcement_create_service,
        name="announcement-create-service",
    ),
]
