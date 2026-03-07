from django.shortcuts import render, redirect
from django.contrib.auth import login, authenticate, logout
from django.contrib.auth.models import User
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from .models import UserProfile

# Registration View
def register_view(request):
    if request.method == 'POST':
        username = request.POST['username']
        email = request.POST['email']
        first_name = request.POST['first_name']
        last_name = request.POST['last_name']
        password1 = request.POST['password1']
        password2 = request.POST['password2']
        
        # Validation
        if password1 != password2:
            messages.error(request, "Passwords don't match!")
            return redirect('register')
        
        if User.objects.filter(username=username).exists():
            messages.error(request, "Username already taken!")
            return redirect('register')
        
        if User.objects.filter(email=email).exists():
            messages.error(request, "Email already registered!")
            return redirect('register')
        
        # Create user
        user = User.objects.create_user(
            username=username,
            email=email,
            password=password1,
            first_name=first_name,
            last_name=last_name
        )
        
        messages.success(request, "Account created successfully! Please login.")
        return redirect('login')
    
    return render(request, 'users/register.html')

# Login View
def login_view(request):
    if request.method == 'POST':
        username = request.POST['username']
        password = request.POST['password']
        
        user = authenticate(request, username=username, password=password)
        
        if user is not None:
            login(request, user)
            messages.success(request, f"Welcome back, {user.username}!")
            return redirect('dashboard')
        else:
            messages.error(request, "Invalid username or password!")
            return redirect('login')
    
    return render(request, 'users/login.html')

# Logout View
@login_required
def logout_view(request):
    logout(request)
    messages.success(request, "You have been logged out successfully!")
    return redirect('login')

# Dashboard View
@login_required
def dashboard_view(request):
    return render(request, 'users/dashboard.html', {'user': request.user})

# Update Profile View
@login_required
def update_profile_view(request):
    user = request.user
    profile = user.userprofile
    
    if request.method == 'POST':
        # Update user fields
        user.first_name = request.POST.get('first_name', user.first_name)
        user.last_name = request.POST.get('last_name', user.last_name)
        user.save()
        
        # Update profile fields
        profile.avatar = request.POST.get('avatar', profile.avatar)
        profile.preferred_category = request.POST.get('preferred_category', profile.preferred_category)
        profile.preferred_difficulty = request.POST.get('preferred_difficulty', profile.preferred_difficulty)
        profile.save()
        
        messages.success(request, "Profile updated successfully!")
        return redirect('dashboard')
    
    # List of available avatars
    avatars = ['👤', '👨‍💻', '👩‍💻', '🎓', '🌟', '🚀', '👑', '🦸', '🧠']
    
    return render(request, 'users/update_profile.html', {
        'user': user,
        'profile': profile,
        'avatars': avatars,
        'current_avatar': profile.avatar
    })