
from django.contrib import admin
from .models import Profile, School, ContactMessage
from django.utils import timezone


@admin.register(Profile)
class ProfileAdmin(admin.ModelAdmin):
    list_display = ('user', 'phone_number', 'middle_name')
    search_fields = (
        'user__username',
        'user__first_name',
        'user__last_name',
        'phone_number',
    )


@admin.register(School)
class SchoolAdmin(admin.ModelAdmin):
    list_display = ('school_name', 'owner', 'academic_year')
    search_fields = ('school_name', 'owner__username')


@admin.register(ContactMessage)
class ContactMessageAdmin(admin.ModelAdmin):

    list_display = (
        'subject',
        'user',
        'created_at',
        'reply_status',
    )

    search_fields = (
        'subject',
        'message',
        'user__username',
        'user__email',
    )

    list_filter = (
        'created_at',
        'replied_at',
    )

    readonly_fields = (
        'user',
        'subject',
        'message',
        'created_at',
        'replied_at',
        'is_read',
    )

    fields = (
        'user',
        'subject',
        'message',
        'created_at',
        'admin_reply',
        'replied_at',
        'is_read',
    )

    def reply_status(self, obj):
        if obj.admin_reply:
            return 'Replied'
        return 'Awaiting Reply'

    reply_status.short_description = 'Status'

    def save_model(self, request, obj, form, change):

        old_reply = ''

        if change:
            old_message = ContactMessage.objects.get(pk=obj.pk)
            old_reply = old_message.admin_reply

        # A new or edited reply should become unread
        if obj.admin_reply and obj.admin_reply != old_reply:
            obj.replied_at = timezone.now()
            obj.is_read = False

        # If the admin removes the reply
        elif not obj.admin_reply:
            obj.replied_at = None
            obj.is_read = False

        super().save_model(request, obj, form, change)

