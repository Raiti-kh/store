from django.shortcuts import render, get_object_or_404
from courses.models import Category
from home.models import Post 
from django.views import View


class CategoryCoursesView(View):
    template_name = 'courses/category_courses.html'

    def get(self, request, slug):
        category = get_object_or_404(Category, slug=slug)
        descendant_categories = category.get_descendants(include_self=True) #All subcategories of this category + main category
        posts = Post.objects.filter(category__in=descendant_categories, available=True)

        context = {
            'category': category,
            'courses': posts,
        }
        return render(request, self.template_name, context)

