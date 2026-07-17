from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.views import LoginView
from django.contrib import messages
from django.utils import timezone
from django.http import HttpRequest, HttpResponse
from .models import Challenge, UserChallenge
from .forms import CustomUserCreationForm, ChallengeForm

def index(request: HttpRequest) -> HttpResponse:
    today = timezone.now().date()
    challenges = Challenge.objects.all()
    context = {'challenges': challenges}

    if request.user.is_authenticated:
        today = timezone.now().date()
        completed_ids = UserChallenge.objects.filter(
            user = request.user,
            completed_at__date = today,
            is_completed = True
        ).values_list('challenge_id', flat = True)
        context['completed_today'] = list(completed_ids)
    
    return render(request, 'core/index.html', context)

def register(request: HttpRequest) -> HttpResponse:
    if request.method == 'POST':
        form = CustomUserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, 'Welcome to CodeHub')
            return redirect('core:index')
    else:
        form = CustomUserCreationForm()
    return render(request, 'core/register.html', {'form': form})

class CustomLoginView(LoginView):
    template_name = 'core/login.html'
    redirect_authenticated_user = True
    
    def get_success_url(self):
        messages.success(self.request, 'Welcome back')
        return '/'

def logout_view(request: HttpRequest) -> HttpResponse:
    logout(request)
    messages.info(request, 'You have logged out of your account')
    return redirect('core:index')


@login_required
def profile(request):
    completed = UserChallenge.objects.filter(
        user=request.user,
        is_completed=True
    ).order_by('-completed_at')
    
    activity_data = request.user.get_activity_data(days=365)
    
    activity_weeks = []
    for i in range(0, len(activity_data), 7):
        week = activity_data[i:i+7]
        activity_weeks.append(week)
    
    context = {
        'completed': completed,
        'total_completed': completed.count(),
        'total_xp': request.user.experience,
        'activity_weeks': activity_weeks,
    }
    return render(request, 'core/profile.html', context)

@login_required
def complete_challenge(request: HttpRequest, challenge_id: int) -> HttpResponse:
    challenge = get_object_or_404(Challenge, id=challenge_id)
    user = request.user
    today = timezone.now().date()
    
    uc, _ = UserChallenge.objects.get_or_create(
        user=user,
        challenge=challenge,
        defaults={'completed_at': timezone.now()}
    )
    
    if uc.is_completed:
        messages.info(request, f'You have already completed the \"{challenge.title}\" today.')
        return redirect('core:index')
    
    uc.is_completed = True
    uc.completed_at = timezone.now()
    uc.save()
    
    user.experience += challenge.xp_reward
    user.level = user.experience // 100 + 1
    
    yesterday = today - timezone.timedelta(days=1)
    if UserChallenge.objects.filter(user=user, completed_at__date=yesterday, is_completed=True).exists():
        user.current_streak += 1
    else:
        user.current_streak = 1
    
    if user.current_streak > user.longest_streak:
        user.longest_streak = user.current_streak
    
    user.save()
    
    messages.success(request, f'Great! +{challenge.xp_reward} XP for "{challenge.title}".')
    return redirect('core:index')

@login_required
def uncomplete_challenge(request: HttpRequest, challenge_id: int) -> HttpResponse:
    challenge = get_object_or_404(Challenge, id=challenge_id)
    user = request.user
    
    try:
        uc = UserChallenge.objects.get(user=user, challenge=challenge)
    except UserChallenge.DoesNotExist:
        messages.warning(request, f'You didn\'t complete the "{challenge.title}"!')
        return redirect('core:index')
    
    if not uc.is_completed:
        messages.info(request, f'You already canceled "{challenge.title}"!')
        return redirect('core:index')
    
    uc.is_completed = False
    uc.completed_at = None
    uc.save()
    
    user.experience -= challenge.xp_reward
    if user.experience < 0:
        user.experience = 0
    
    user.level = user.get_level()
    if user.level < 1:
        user.level = 1
    
    recalc_streak(user)
    
    user.save()
    
    messages.info(request, f'You canceled "{challenge.title}". -{challenge.xp_reward} XP')
    return redirect('core:index')


def recalc_streak(user):
    today = timezone.now().date()
    
    completed_dates = UserChallenge.objects.filter(
        user=user,
        is_completed=True,
        completed_at__isnull=False
    ).dates('completed_at', 'day')
    
    dates_set = set(completed_dates)
    
    streak = 0
    day = today
    while day in dates_set:
        streak += 1
        day -= timezone.timedelta(days=1)
    
    user.current_streak = streak
    
    if streak > user.longest_streak:
        user.longest_streak = streak

@login_required
def create_challenge(request: HttpRequest) -> HttpResponse:
    if request.method == 'POST':
        form = ChallengeForm(request.POST)
        if form.is_valid():
            challenge = form.save(commit=False)
            challenge.created_by = request.user
            challenge.by_system = False
            challenge.save()
            messages.success(request, f'Your challenge "{challenge.title}" created!')
            return redirect('core:index')
    else:
        form = ChallengeForm()
    
    return render(request, 'core/create_challenge.html', {'form': form})

