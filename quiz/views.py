from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .models import Category, SubCategory, Question, QuizResult
import random
from django.db.models import Count, Avg
from django.db.models.functions import TruncDate
from .hf_quiz import generate_questions

@login_required
def quiz_home(request):
    """Main quiz page showing all categories"""
    categories = Category.objects.all()
    return render(request, 'quiz/home.html', {
        'categories': categories,
        'user': request.user
    })

@login_required
def category_detail(request, category_id):
    """Show subcategories under a category"""
    category = get_object_or_404(Category, id=category_id)
    subcategories = category.subcategories.all()
    return render(request, 'quiz/category_detail.html', {
        'category': category,
        'subcategories': subcategories
    })

@login_required
def subcategory_detail(request, subcategory_id):
    """Show quiz options for a subcategory"""
    subcategory = get_object_or_404(SubCategory, id=subcategory_id)
    return render(request, 'quiz/subcategory_detail.html', {
        'subcategory': subcategory,
        'difficulties': ['Easy', 'Medium', 'Hard']
    })

@login_required
def take_quiz(request, subcategory_id, difficulty):
    """Take a quiz with AI-generated questions"""
    subcategory = get_object_or_404(SubCategory, id=subcategory_id)
    
    # Try to get AI-generated questions first
    try:
        # Generate questions using ChatGPT
        ai_questions = generate_questions(
            topic=subcategory.name,
            difficulty=difficulty,
            num_questions=5
        )
        
        # Convert AI questions to temporary objects
        questions = []
        for q_data in ai_questions:
            # Create temporary question object (not saved to DB)
            class TempQuestion:
                pass
            
            q = TempQuestion()
            q.id = random.randint(1000, 9999)  # Temporary ID
            q.question_text = q_data['question']
            q.option1 = q_data['options'][0]
            q.option2 = q_data['options'][1]
            q.option3 = q_data['options'][2]
            q.option4 = q_data['options'][3]
            q.correct_option = q_data['correct']
            q.explanation = q_data['explanation']
            questions.append(q)
            
    except Exception as e:
        print(f"AI generation failed, using database questions: {e}")
        # Fallback to database questions
        questions = list(Question.objects.filter(
            subcategory=subcategory, 
            difficulty=difficulty
        ))
        
        # If still no questions, create sample
        if not questions:
            for i in range(1, 6):
                q = Question.objects.create(
                    subcategory=subcategory,
                    question_text=f"Sample Question {i} about {subcategory.name}?",
                    option1="First option",
                    option2="Second option",
                    option3="Third option",
                    option4="Fourth option",
                    correct_option=1,
                    difficulty=difficulty,
                    explanation=f"This is the explanation for question {i}."
                )
                questions.append(q)
    
    # Shuffle questions
    random.shuffle(questions)
    questions = questions[:5]
    
    if request.method == 'POST':
        # Calculate score and collect answers
        score = 0
        answers_data = []
        
        for q in questions:
            user_answer = request.POST.get(f'question_{q.id}')
            is_correct = False
            
            if user_answer and int(user_answer) == q.correct_option:
                score += 1
                is_correct = True
            
            # Store answer data for explanation
            answers_data.append({
                'question': q.question_text,
                'user_answer': int(user_answer) if user_answer else None,
                'correct_answer': q.correct_option,
                'options': [q.option1, q.option2, q.option3, q.option4],
                'is_correct': is_correct,
                'explanation': q.explanation
            })
        
        total = len(questions)
        percentage = (score / total) * 100
        
        # Save result
        result = QuizResult.objects.create(
            user=request.user,
            subcategory=subcategory,
            difficulty=difficulty,
            score=score,
            total_questions=total,
            percentage=percentage,
            time_taken=0
        )
        
        # Store answers in session for result page
        request.session['last_quiz_answers'] = {
            'answers': answers_data,
            'result_id': result.id
        }
        
        messages.success(request, f"Quiz completed! You scored {score}/{total} ({percentage:.1f}%)")
        return redirect('quiz_result', result_id=result.id)
    
    return render(request, 'quiz/take_quiz.html', {
        'subcategory': subcategory,
        'difficulty': difficulty,
        'questions': questions,
        'ai_generated': True  # Flag to indicate AI-generated questions
    })

@login_required
def quiz_result(request, result_id):
    """Show quiz result"""
    result = get_object_or_404(QuizResult, id=result_id, user=request.user)
    return render(request, 'quiz/result.html', {
        'result': result
    })

@login_required
def my_results(request):
    """Show user's quiz history"""
    results = QuizResult.objects.filter(user=request.user).order_by('-completed_at')
    return render(request, 'quiz/my_results.html', {
        'results': results
    })

@login_required
def statistics_view(request):
    """Show user's performance statistics"""
    results = QuizResult.objects.filter(user=request.user)
    
    # Overall statistics
    total_quizzes = results.count()
    avg_score = results.aggregate(Avg('percentage'))['percentage__avg'] or 0
    
    # Performance by category
    category_stats = []
    for subcategory in SubCategory.objects.all():
        sub_results = results.filter(subcategory=subcategory)
        if sub_results.exists():
            avg = sub_results.aggregate(Avg('percentage'))['percentage__avg']
            category_stats.append({
                'name': subcategory.name,
                'avg': round(avg, 1),
                'count': sub_results.count()
            })
    
    # Recent activity
    recent_results = results.order_by('-completed_at')[:10]
    
    return render(request, 'quiz/statistics.html', {
        'total_quizzes': total_quizzes,
        'avg_score': round(avg_score, 1),
        'category_stats': category_stats,
        'recent_results': recent_results
    })
from django.db.models import Count, Avg
from django.db.models.functions import TruncDate

@login_required
def statistics_view(request):
    """Show user's performance statistics"""
    results = QuizResult.objects.filter(user=request.user)
    
    # Overall statistics
    total_quizzes = results.count()
    avg_score = results.aggregate(Avg('percentage'))['percentage__avg'] or 0
    
    # Performance by category
    category_stats = []
    for subcategory in SubCategory.objects.all():
        sub_results = results.filter(subcategory=subcategory)
        if sub_results.exists():
            avg = sub_results.aggregate(Avg('percentage'))['percentage__avg']
            category_stats.append({
                'name': subcategory.name,
                'avg': round(avg, 1),
                'count': sub_results.count()
            })
    
    # Recent activity
    recent_results = results.order_by('-completed_at')[:10]
    
    return render(request, 'quiz/statistics.html', {
        'total_quizzes': total_quizzes,
        'avg_score': round(avg_score, 1),
        'category_stats': category_stats,
        'recent_results': recent_results
    })
@login_required
def leaderboard(request):
    """Show top performers"""
    from django.db.models import Avg, Count
    
    # Get all users with their average scores
    users_scores = QuizResult.objects.values(
        'user__username', 
        'user__first_name',
        'user__userprofile__avatar'
    ).annotate(
        avg_score=Avg('percentage'),
        quizzes_taken=Count('id')
    ).filter(quizzes_taken__gte=1).order_by('-avg_score')[:10]
    
    # Get current user's stats
    user_stats = QuizResult.objects.filter(user=request.user).aggregate(
        avg_score=Avg('percentage'),
        total=Count('id')
    )
    
    # Get current user's rank
    all_users = QuizResult.objects.values('user__username').annotate(
        avg_score=Avg('percentage')
    ).filter(avg_score__isnull=False).order_by('-avg_score')
    
    user_rank = None
    for i, user in enumerate(all_users, 1):
        if user['user__username'] == request.user.username:
            user_rank = i
            break
    
    return render(request, 'quiz/leaderboard.html', {
        'leaderboard': users_scores,
        'user_rank': user_rank,
        'user_avg': user_stats['avg_score'] or 0,
        'user_total': user_stats['total'] or 0
    })