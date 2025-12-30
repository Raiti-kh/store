from django.db import models
from mptt.models import MPTTModel, TreeForeignKey


class Course(models.Model):
    title = models.CharField(max_length=200)
    category = models.ForeignKey('Category', on_delete=models.CASCADE, related_name='courses')
    description = models.TextField(blank=True, null=True)
    intro = models.TextField(blank=True, null=True)
    image = models.ImageField(upload_to='courses/', null=True, blank=True)
    
    def __str__(self):
        return self.title


class Category(MPTTModel): 
    name = models.CharField(max_length=100)
    slug = models.SlugField(unique=True)  
    parent = TreeForeignKey('self', on_delete=models.CASCADE, null=True, blank=True, related_name='children')

    class MPTTMeta:
        order_insertion_by = ['name']

    def __str__(self):
        return self.name

