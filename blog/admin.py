from django.contrib import admin
from .models import Post
from . import pendo_track


class PostAdmin(admin.ModelAdmin):

    def save_model(self, request, obj, form, change):
        super().save_model(request, obj, form, change)

        if change:
            pendo_track.track(
                "blog_post_updated",
                visitor_id=request.user.pk,
                account_id="system",
                properties={
                    "post_id": str(obj.pk),
                    "post_title": str(obj.title)[:100],
                    "author_id": str(obj.author_id),
                    "author_username": str(obj.author),
                    "is_published": str(bool(obj.published_date)),
                    "text_length": str(len(obj.text)),
                    "fields_changed": ",".join(form.changed_data)[:200],
                },
            )
        else:
            pendo_track.track(
                "blog_post_created",
                visitor_id=request.user.pk,
                account_id="system",
                properties={
                    "post_id": str(obj.pk),
                    "post_title": str(obj.title)[:100],
                    "author_id": str(obj.author_id),
                    "author_username": str(obj.author),
                    "has_published_date": str(bool(obj.published_date)),
                    "text_length": str(len(obj.text)),
                },
            )

    def delete_model(self, request, obj):
        post_age_days = ""
        if obj.created_date:
            from django.utils import timezone
            delta = timezone.now() - obj.created_date
            post_age_days = str(delta.days)

        pendo_track.track(
            "blog_post_deleted",
            visitor_id=request.user.pk,
            account_id="system",
            properties={
                "post_id": str(obj.pk),
                "post_title": str(obj.title)[:100],
                "author_id": str(obj.author_id),
                "author_username": str(obj.author),
                "was_published": str(bool(obj.published_date)),
                "post_age_days": post_age_days,
            },
        )

        super().delete_model(request, obj)


admin.site.register(Post, PostAdmin)
