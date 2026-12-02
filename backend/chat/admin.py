from django.contrib import admin

from .models import Chat, Message


class MessageInline(admin.TabularInline):
    model = Message
    extra = 0
    readonly_fields = ("sender", "text", "created_at")


@admin.register(Chat)
class ChatAdmin(admin.ModelAdmin):
    list_display = ("item", "owner", "interested", "updated_at")
    search_fields = ("item__title", "owner__email", "interested__email")
    inlines = [MessageInline]
