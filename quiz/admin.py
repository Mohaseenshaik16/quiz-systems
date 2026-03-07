from django.contrib import admin
from .models import Category, SubCategory, Question, QuizResult

@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ['name', 'icon', 'created_at']
    search_fields = ['name']

@admin.register(SubCategory)
class SubCategoryAdmin(admin.ModelAdmin):
    list_display = ['name', 'category', 'icon']
    list_filter = ['category']
    search_fields = ['name']

@admin.register(Question)
class QuestionAdmin(admin.ModelAdmin):
    list_display = ['question_text', 'subcategory', 'difficulty', 'created_at']
    list_filter = ['subcategory', 'difficulty']
    search_fields = ['question_text']

@admin.register(QuizResult)
class QuizResultAdmin(admin.ModelAdmin):
    list_display = ['user', 'subcategory', 'score', 'total_questions', 'percentage', 'completed_at']
    list_filter = ['subcategory', 'difficulty']
    search_fields = ['user__username']