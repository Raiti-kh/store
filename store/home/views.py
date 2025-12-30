from django.shortcuts import render, redirect, get_object_or_404
from django.db.models import Q
from django.urls import reverse
from django.views.generic import View
from .models import Post, Comment, Subscription, Plan, PostVideo
from django.contrib.auth.mixins import LoginRequiredMixin
from django.contrib import messages
from .forms import PostUpdateForm, CommentCreatedForm, CommentReplyForm, SubscriptionForm
from django.utils.text import slugify
from django.contrib.auth.decorators import login_required
from django.utils.decorators import method_decorator
from django.core.paginator import Paginator
from django.http import JsonResponse
from .zarinpal import ZarinPal
from django.conf import settings
from django.utils import timezone
from datetime import timedelta
import json



class HomeView(View):
    def get(self, request):
        posts = Post.objects.filter(available=True)  
        paginator = Paginator(posts, 6)
        page_number = request.GET.get('page')
        page_obj = paginator.get_page(page_number)

        return render(request, 'home/home.html', {
            'page_obj': page_obj
        })


class PostDetailView(View):
    form_class = CommentCreatedForm 
    form_class_reply = CommentReplyForm

    def setup(self, request, *args, **kwargs):
        self.post_instance = get_object_or_404(Post, pk=kwargs['post_id'], slug=kwargs['post_slug'])
        return super().setup(request, *args, **kwargs)

    def get(self, request, *args, **kwargs):
    # If the post was premium and the user was not subscribed send a message
        if self.post_instance.is_premium:
            if not request.user.is_authenticated:
                messages.warning(request, 'You must login to view premium content. ')
                return redirect('accounts:login')
            if not hasattr(request.user, 'subscription') or not request.user.subscription.is_active:
                messages.error(request, 'You do not have an active subscription.', 'danger')
                return redirect('home:home')

        comments = self.post_instance.pcomments.filter(is_reply=False)
        category = self.post_instance.category

        # Main parent handle
        if hasattr(category, 'get_root'):
            root_category = category.get_root()
        else:
            root_category = category

       # All categories including root and children
        if hasattr(root_category, 'get_descendants'):
            related_categories = [root_category] + list(root_category.get_descendants())
        else:
            related_categories = [root_category]

        # get related post  
        related_posts = Post.objects.filter(
            category__in=related_categories,
            available=True
        ).exclude(id=self.post_instance.id)[:3]

        return render(request, 'home/detail.html', {
            'post': self.post_instance,
            'comments': comments,
            'form': self.form_class,
            'reply_form': self.form_class_reply,
            'related_posts': related_posts,
        })



    @method_decorator(login_required)
    def post(self, request, *args, **kwargs):
        form = self.form_class(request.POST, request.FILES)
        if form.is_valid():
            new_comment = form.save(commit=False)
            new_comment.user = request.user
            new_comment.post = self.post_instance
            new_comment.save()
            messages.success(request, 'your comment submitted successfully.', 'success')
            return redirect('home:post_detail', self.post_instance.id, self.post_instance.slug)



class PostDleteView(LoginRequiredMixin, View):
    def get(self, request, post_id):
        post = Post.objects.get(pk=post_id)
        if post.user.id == request.user.id :
            post.delete()
            messages.success(request, 'this post deleted successfully.', 'success')
        else:
            messages.error(request, 'you can not deleted post.', 'danger')  
        return redirect ('home:home')

class PostUpdateView( LoginRequiredMixin, View):
    form_class = PostUpdateForm
    #It runs before dispatch, just to prepare the request, and args and kwargs are where you can set things on self.
    def setup(self, request, *args, **kwargs):
        self.post_instance =  Post.objects.get(pk=kwargs['post_id'])
        return super().setup(request, *args, **kwargs)
    
   #When a request comes in, this is executed first It detects whether it is GET or POST or... Then it calls the correct method
    def dispatch(self, request, *args, **kwargs):
        post = self.post_instance
        if not post.user.id == request.user.id :
            messages.error(request, 'you can not updated post.', 'danger')
            return redirect('home:home')
        return super().dispatch(request, *args, **kwargs)
    
    def get ( self, request, *args, **kwargs ):
       post = self.post_instance
       form = self.form_class(instance=post)
       return render(request, 'home/update.html', {'form':form})

    def post(self, request, *args, **kwargs):
        post = self.post_instance
        post_form = PostUpdateForm(request.POST, request.FILES, instance=post)
        video_file = request.FILES.get('video')

        if post_form.is_valid():
            post_form.save()

            if video_file:
                # ایجاد رکورد جداگانه برای ویدئو
                video_instance = PostVideo.objects.create(
                    post=post,
                    video=video_file,
                    video_name=f"J{PostVideo.objects.filter(post=post).count() + 1}"
                )

            messages.success(request, 'Post updated successfully.', 'success')
            return redirect('home:post_detail', post.id, post.slug)

        return render(request, 'home/update.html', {'form': post_form})


class PostAddReplyView(LoginRequiredMixin, View):
    form_class = CommentReplyForm

    def post(self, request, post_id, comment_id):
        post = get_object_or_404(Post, id=post_id)
        parent_comment = get_object_or_404(Comment, id=comment_id)
        form = self.form_class(request.POST)
        if form.is_valid():
            reply = form.save(commit=False)
            reply.user = request.user
            reply.post = post
            reply.reply = parent_comment  
            reply.is_reply = True
            reply.save()
            messages.success(request, 'your reply submitted.', 'success')
        return redirect('home:post_detail', post.id, post.slug)


class SearchView(View):
    def get(self, request):
        q = request.GET.get('q')
        posts = Post.objects.filter(available=True)

        if q:
            posts = posts.filter(
                Q(name__icontains=q) | Q(discription__icontains=q)
            ).distinct()

        paginator = Paginator(posts, 6)
        page_number = request.GET.get('page')
        page_obj = paginator.get_page(page_number)

        return render(request, 'home/search_results.html', {
            'page_obj': page_obj,
            'query': q
        })


class ToggleFavoriteView(LoginRequiredMixin, View):
    def post(self, request, *args, **kwargs):
        try:
            data = json.loads(request.body.decode('utf-8'))
            post_id = data.get('course_id') 
        except Exception:
            return JsonResponse({'error': 'invalid_json'}, status=400)

        post = get_object_or_404(Post, id=post_id)
        profile = request.user.profile

        
        if post in profile.favorites.all():
            profile.favorites.remove(post)
            added = False
        else:
            profile.favorites.add(post)
            added = True

        return JsonResponse({'added': added})


class SubscriptionView(LoginRequiredMixin, View):
    def get(self, request):
        form = SubscriptionForm()
        return render(request, "home/subscription.html", {"form": form})

    def post(self, request):
        form = SubscriptionForm(request.POST)
        if not form.is_valid():
            return render(request, "home/subscription.html", {"form": form})

        plan = form.cleaned_data["plan"]  
        request.session["selected_plan_id"] = plan.id

        amount = plan.price * 10  # toman → rial

        callback_full = settings.BASE_URL + reverse("home:subscription_verify")
        zp = ZarinPal(settings.ZARINPAL_MERCHANT_ID, callback_full)
        res = zp.send_request(amount=amount, description=f"Purchase subscription{plan.title}")

        if res.get("payment_url"):
            return redirect(res["payment_url"])


        messages.error(request, res.get("message"))
        return render(request, "home/subscription.html", {"form": form})


class SubscriptionVerifyView(LoginRequiredMixin, View):
    def get(self, request):
        plan_id = request.session.get("selected_plan_id")

        if not plan_id:
            messages.error(request, "No subscription selected!")
            return redirect("home:subscription")

        plan = get_object_or_404(Plan, id=plan_id)
        amount = plan.price * 10

        zp = ZarinPal(settings.ZARINPAL_MERCHANT_ID, settings.BASE_URL + reverse("home:subscription_verify"))
        res = zp.verify(request, amount=amount)

        if res.get("transaction") and res.get("pay"):
            sub, _ = Subscription.objects.get_or_create(user=request.user)
            sub.plan = plan
            sub.start_date = timezone.now()
            sub.end_date = timezone.now() + timedelta(days=plan.duration_days)
            sub.is_active = True
            sub.save()

            del request.session["selected_plan_id"]

            messages.success(request,f"Successful payment — Tracking code:{res['RefID']}")
            return redirect("home:home")

        messages.error(request, res.get("message"))
        return redirect("home:subscription")