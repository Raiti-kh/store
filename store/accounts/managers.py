from django.contrib.auth.models import BaseUserManager



class UserManager(BaseUserManager):
    def create_user(self, phone_number, password, email, username):
        if not phone_number:
            raise ValueError('user must have phone number.')
        if not email:
            raise ValueError('User must have an email address.')
        if not username:
            raise ValueError('User must have a username.')
        

        user = self.model(
            phone_number=phone_number,
            email=email,
            username=username
        )

        user.set_password(password)
        user.save(using=self._db)
        return user
    
    def create_superuser(self, phone_number, email, username, password):
        user = self.create_user(phone_number, password=password, email=email, username=username)
        user.is_admin = True
        user.is_staff = True      
        user.is_superuser = True
        user.save(using=self._db)
        return user
        