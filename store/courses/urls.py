from django.urls import path
from . import views

app_name = 'courses'
urlpatterns = [
    path('category/<slug:slug>/', views.CategoryCoursesView.as_view(), name='category_courses'),
]
