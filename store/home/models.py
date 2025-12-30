from django.db import models
from django.conf import settings
from django.urls import reverse
from courses.models import Category  
from ckeditor_uploader.fields import RichTextUploadingField
from django.utils import timezone
from datetime import timedelta

class Post(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='posts')
    category = models.ForeignKey(Category, on_delete=models.CASCADE, related_name='posts')
    name = models.CharField(max_length=200)
    slug = models.SlugField(max_length=200, unique=True)
    discription = RichTextUploadingField(null=True, blank=True)
    intro = models.TextField( blank=True, null=True)
    available = models.BooleanField(default=True)
    is_premium = models.BooleanField(default=False)
    created = models.DateTimeField(auto_now_add=True)
    updated = models.DateTimeField(auto_now=True)
    video = models.FileField(upload_to="posts/videos/", blank=True, null=True)
    video_name = models.CharField(max_length=20, blank=True, null=True)

    class Meta:
        ordering = ('-created',)


    image = models.ImageField(upload_to="posts/", blank=True, null=True)

    def __str__(self):
        return self.name
    #Returns the exact URL of a post's details page.
    def get_absolute_url(self):
        return reverse('home:post_detail', args=[self.id, self.slug])

    @property #Convert method to field
    def category_path(self):
        category = self.category
        path = [category.name]
        while category.parent:
            category = category.parent
            path.append(category.name)
        return " -> ".join(path[::-1])

class PostVideo(models.Model):
    post = models.ForeignKey('Post', on_delete=models.CASCADE, related_name='videos')
    video = models.FileField(upload_to="posts/videos/")
    video_name = models.CharField(max_length=20, blank=True, null=True)
    created = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.video_name or f"Video {self.id}"


class Comment(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='ucomments')
    post = models.ForeignKey('Post', on_delete=models.CASCADE, related_name='pcomments')
    reply = models.ForeignKey('self', on_delete=models.CASCADE, related_name='replies', blank=True, null=True)
    is_reply = models.BooleanField(default=False)
    body = models.TextField(max_length=400)
    created = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f'{self.user} - {self.body[:30]}'

    @property  
    def replies_list(self):
       #All direct replies to this comment
        return self.replies.filter(is_reply=True)

    def all_replies(self):
       #Multi-level replays
        result = []
        for r in self.replies_list:
            result.append(r)
            result.extend(r.all_replies())
        return result


class Plan(models.Model):
    title = models.CharField(max_length=50)
    duration_days = models.PositiveIntegerField()
    price = models.PositiveIntegerField()  # toman

    def __str__(self):
        return f"{self.title} - {self.price}T"



class Subscription(models.Model):
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='subscription')
    plan = models.ForeignKey(Plan, on_delete=models.SET_NULL, null=True)
    start_date = models.DateTimeField(auto_now_add=True)
    end_date = models.DateTimeField(blank=True, null=True)
    is_active = models.BooleanField(default=True)

    def save(self, *args, **kwargs):
        if not self.end_date and self.plan:
            self.end_date = timezone.now() + timedelta(days=self.plan.duration_days)
        super().save(*args, **kwargs)

    def remaining_days(self):
        if not self.is_active or not self.end_date:
            return 0
        delta = self.end_date - timezone.now()
        return max(delta.days, 0)

    def is_active_subscription(self):
        return self.is_active and self.end_date > timezone.now()

    def __str__(self):
        return f"{self.user.username} - {self.plan.title}"


