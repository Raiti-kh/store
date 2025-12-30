from django import forms
from .models import Post, Comment, Plan, PostVideo

class PostUpdateForm(forms.ModelForm):
    class Meta:
        model = Post
        fields = ('name', 'category', 'discription', 'intro', 'image', 'is_premium')

class PostVideoForm(forms.ModelForm):
    class Meta:
        model = PostVideo
        fields = ('video',)

class CommentCreatedForm(forms.ModelForm):
    class Meta:
        model = Comment
        fields = ('body',)
        widgets = {
            'body' : forms.Textarea(attrs={'class': 'form-control'})
        }

class CommentReplyForm(forms.ModelForm):
    class Meta:
        model = Comment
        fields = ('body',)

class PostSearchForm(forms.Form):
    search = forms.CharField()

class SubscriptionForm(forms.Form):
    plan = forms.ModelChoiceField(queryset=Plan.objects.all(), widget=forms.RadioSelect)
