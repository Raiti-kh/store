from django.contrib import admin
from .models import Post, Comment, Subscription, Plan

@admin.register(Post)
class PostAdmin(admin.ModelAdmin):
    list_display = ('name', 'category', 'available', 'created', 'updated')
    list_filter = ('available', 'created', 'updated', 'category')
    search_fields = ('name', 'intro')
    prepopulated_fields = {'slug': ('name',)} #Automatic field


@admin.register(Comment)
class CommentAdmin(admin.ModelAdmin):
    list_display = ('user', 'post', 'body', 'created', 'is_reply')
    list_filter = ('is_reply', 'created')
    search_fields = ('body', 'user__username')

@admin.register(Plan)
class PlanAdmin(admin.ModelAdmin):
    list_display = ("title", "duration_days", "price")

@admin.register(Subscription)
class SubscriptionAdmin(admin.ModelAdmin):
    list_display = ("user", "plan", "start_date", "end_date", "is_active")
    list_filter = ("is_active", "plan")