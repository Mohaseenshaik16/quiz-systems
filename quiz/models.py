from django.db import models
from django.contrib.auth.models import User

class Category(models.Model):
    """Main quiz categories - like Academic, Entertainment, etc."""
    CATEGORY_CHOICES = [
        ('Academic', 'Academic'),
        ('Entertainment', 'Entertainment'),
        ('General', 'General Knowledge'),
    ]
    
    name = models.CharField(max_length=50, choices=CATEGORY_CHOICES, unique=True)
    description = models.TextField(blank=True)
    icon = models.CharField(max_length=10, default='📚')  # Emoji icon
    created_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return self.name
    
    class Meta:
        verbose_name_plural = "Categories"

class SubCategory(models.Model):
    """Subcategories under main categories - like Physics, Movies, etc."""
    name = models.CharField(max_length=100)
    category = models.ForeignKey(Category, on_delete=models.CASCADE, related_name='subcategories')
    description = models.TextField(blank=True)
    icon = models.CharField(max_length=10, default='📖')
    
    def __str__(self):
        return f"{self.category.name} - {self.name}"

class Question(models.Model):
    """Quiz questions"""
    DIFFICULTY_CHOICES = [
        ('Easy', 'Easy'),
        ('Medium', 'Medium'),
        ('Hard', 'Hard'),
    ]
    
    subcategory = models.ForeignKey(SubCategory, on_delete=models.CASCADE, related_name='questions')
    question_text = models.TextField()
    option1 = models.CharField(max_length=200)
    option2 = models.CharField(max_length=200)
    option3 = models.CharField(max_length=200)
    option4 = models.CharField(max_length=200)
    correct_option = models.IntegerField(choices=[(1, 'Option 1'), (2, 'Option 2'), (3, 'Option 3'), (4, 'Option 4')])
    difficulty = models.CharField(max_length=10, choices=DIFFICULTY_CHOICES, default='Medium')
    explanation = models.TextField(blank=True, help_text="Explanation for the correct answer")
    created_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return f"{self.subcategory} - {self.question_text[:50]}"

class QuizResult(models.Model):
    """Store user quiz results"""
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='quiz_results')
    subcategory = models.ForeignKey(SubCategory, on_delete=models.CASCADE)
    difficulty = models.CharField(max_length=10)
    score = models.IntegerField()
    total_questions = models.IntegerField()
    percentage = models.FloatField()
    time_taken = models.IntegerField(default=0, help_text="Time taken in seconds")
    completed_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return f"{self.user.username} - {self.subcategory} - {self.score}/{self.total_questions}"
