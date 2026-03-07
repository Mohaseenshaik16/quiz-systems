from django.urls import path
from . import views

urlpatterns = [
    path('', views.quiz_home, name='quiz_home'),
    path('category/<int:category_id>/', views.category_detail, name='category_detail'),
    path('subcategory/<int:subcategory_id>/', views.subcategory_detail, name='subcategory_detail'),
    path('take-quiz/<int:subcategory_id>/<str:difficulty>/', views.take_quiz, name='take_quiz'),
    path('result/<int:result_id>/', views.quiz_result, name='quiz_result'),
    path('my-results/', views.my_results, name='my_results'),
    path('statistics/', views.statistics_view, name='quiz_statistics'),
    path('leaderboard/', views.leaderboard, name='leaderboard'),
]