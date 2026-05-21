from django.contrib import admin
from django.utils import timezone

from .models import Post
from . import pendo_track


class PostAdmin(admin.ModelAdmin):

    def save_model(self, request, obj, form, change):
        super().save_model(request, obj, form, change)

        if change:
            # Track blog post updated event
            pendo_track.track(
                "blog_post_updated",
                visitor_id=request.user.pk,
                account_id="system",
                properties={
                    "post_id": str(obj.pk),
                    "post_title": str(obj.title)[:100],
                    "author_id": str(obj.author_id),
                    "author_username": str(obj.author.username) if obj.author_id else "",
                    "text_length": str(len(obj.text)),
                    "is_published": str(bool(obj.published_date)),
                    "fields_changed": ",".join(sorted(form.changed_data))[:200],
                },
            )
        else:
            # Track blog post created event
            pendo_track.track(
                "blog_post_created",
                visitor_id=request.user.pk,
                account_id="system",
                properties={
                    "post_id": str(obj.pk),
                    "post_title": str(obj.title)[:100],
                    "author_id": str(obj.author_id),
                    "author_username": str(obj.author.username) if obj.author_id else "",
                    "text_length": str(len(obj.text)),
                    "has_published_date": str(bool(obj.published_date)),
                    "created_date": obj.created_date.isoformat() if obj.created_date else "",
                },
            )

    def delete_model(self, request, obj):
        # Capture metadata before deletion
        post_id = str(obj.pk)
        post_title = str(obj.title)[:100]
        author_id = str(obj.author_id)
        author_username = str(obj.author.username) if obj.author_id else ""
        was_published = str(bool(obj.published_date))
        post_age_days = ""
        if obj.created_date:
            delta = timezone.now() - obj.created_date
            post_age_days = str(delta.days)

        super().delete_model(request, obj)

        # Track blog post deleted event
        pendo_track.track(
            "blog_post_deleted",
            visitor_id=request.user.pk,
            account_id="system",
            properties={
                "post_id": post_id,
                "post_title": post_title,
                "author_id": author_id,
                "author_username": author_username,
                "was_published": was_published,
                "post_age_days": post_age_days,
            },
        )


admin.site.register(Post, PostAdmin)
