from django.contrib import admin
from .models import (
    AllocationPool,
    AllocationTransfer,
    Announcement,
    AnnouncementMove,
    Category,
)


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ("name",)
    search_fields = ("name",)


@admin.register(Announcement)
class AnnouncementAdmin(admin.ModelAdmin):
    list_display = ("title", "category", "created_at")
    list_filter = ("category",)
    search_fields = ("title", "message")


@admin.register(AllocationPool)
class AllocationPoolAdmin(admin.ModelAdmin):
    list_display = ("name", "available")


@admin.register(AllocationTransfer)
class AllocationTransferAdmin(admin.ModelAdmin):
    list_display = ("source", "destination", "quantity", "created_at")


@admin.register(AnnouncementMove)
class AnnouncementMoveAdmin(admin.ModelAdmin):
    list_display = (
        "announcement",
        "source_category",
        "destination_category",
        "created_at",
    )
