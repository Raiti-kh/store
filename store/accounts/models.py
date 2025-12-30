from django.db import models
from django.contrib.auth.models import AbstractBaseUser, PermissionsMixin
from .managers import UserManager
from phonenumber_field.modelfields import PhoneNumberField



class User(AbstractBaseUser, PermissionsMixin):
    email = models.EmailField(max_length=255, unique=True)
    phone_number = PhoneNumberField( unique=True, region='IR')
    username = models.CharField(max_length=100)
    age= models.CharField(default=0)
    is_active = models.BooleanField(default=True)
    is_admin = models.BooleanField(default=False)
    is_staff = models.BooleanField(default=False)
    objects = UserManager()
    
    USERNAME_FIELD = 'phone_number'
    REQUIRED_FIELDS = ['email','username']
    
    def __str__(self):
        return self.email
    
    def has_perm(self, perm, obj=None):
        return True
    
    def has_module_perms(self, app_label): 
        return True
    
    
class OtpCode(models.Model):
    phone_number = PhoneNumberField(unique=True, region='IR')
    code = models.PositiveSmallIntegerField()
    created = models.DateTimeField(auto_now=True)
    
    
    def __str__(self):
        return f'{self.phone_number} - {self.code} - {self.created}'
    

class Profile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    age = models.PositiveSmallIntegerField(default=0)
    reputation = models.IntegerField(default=0)
    favorites = models.ManyToManyField('home.Post', blank=True, related_name='liked_by')

    def __str__(self):
        return self.user.username

