from django.contrib import admin
from mptt.admin import DraggableMPTTAdmin
from .models import Category


admin.site.register(Category, DraggableMPTTAdmin)