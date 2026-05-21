from django.db import models
from django.utils import timezone

from . import pendo_track


class Post(models.Model):
    author = models.ForeignKey('auth.User')
    title = models.CharField(max_length=200)
    text = models.TextField()
    created_date = models.DateTimeField(
            default=timezone.now)
    published_date = models.DateTimeField(
            blank=True, null=True)

    def publish(self):
        self.published_date = timezone.now()
        self.save()

        # Track blog post published event
        time_to_publish = ""
        if self.created_date:
            delta = self.published_date - self.created_date
            time_to_publish = str(int(delta.total_seconds()))

        pendo_track.track(
            "blog_post_published",
            visitor_id=self.author_id,
            account_id="system",
            properties={
                "post_id": str(self.pk),
                "post_title": str(self.title)[:100],
                "author_id": str(self.author_id),
                "author_username": str(self.author.username) if self.author_id else "",
                "text_length": str(len(self.text)),
                "created_date": self.created_date.isoformat() if self.created_date else "",
                "published_date": self.published_date.isoformat(),
                "time_to_publish": time_to_publish,
            },
        )

    def __str__(self):
        return self.title
