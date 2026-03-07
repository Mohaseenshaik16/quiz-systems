from django.db import models
from django.contrib.auth.models import User
from django.db.models.signals import post_save
from django.dispatch import receiver

class UserProfile(models.Model):
    # Link to Django's built-in User model
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    
    # Additional fields for your requirements
    avatar = models.CharField(max_length=20, default='👤')
    
    # Preferences for quiz
    preferred_category = models.CharField(
        max_length=50, 
        choices=[
            ('Academic', 'Academic'),
            ('Entertainment', 'Entertainment'),
            ('General', 'General Knowledge')
        ],
        default='General'
    )
    
    preferred_difficulty = models.CharField(
        max_length=10,
        choices=[
            ('Easy', 'Easy'),
            ('Medium', 'Medium'),
            ('Hard', 'Hard')
        ],
        default='Medium'
    )
    
    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    def __str__(self):
        return f"{self.user.username}'s Profile"

# Signal to automatically create UserProfile when User is created
@receiver(post_save, sender=User)
def create_user_profile(sender, instance, created, **kwargs):
    if created:
        UserProfile.objects.create(user=instance)

@receiver(post_save, sender=User)
def save_user_profile(sender, instance, **kwargs):
    instance.userprofile.save()
