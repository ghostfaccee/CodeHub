from django.db import models
from django.contrib.auth.models import AbstractUser
from django.utils import timezone
from django.core.validators import MinValueValidator, MaxValueValidator
from datetime import timedelta

class User(AbstractUser):
    # username is already available because we inherit from the AbstractUser class
    # hashed_password is already available because we inherit from AbstractUser class
    # email is already available because we inherit from ther AbstractUser class
    experience = models.IntegerField(default = 0)
    level = models.IntegerField(default = 1)
    current_streak = models.IntegerField(default = 0)
    longest_streak = models.IntegerField(default = 0)

    def get_level(self):
        if self.experience == 0:
            return 1
        
        total_required = 0
        for lvl in range(1, 101):
            total_required += lvl * 100
            if self.experience < total_required:
                return lvl
        return 100
    
    def get_xp_for_next_level(self):
        current_level = self.get_level()
        total_required = 0
        for lvl in range(1, current_level + 1):
            total_required += lvl * 100
        
        next_level_required = total_required + (current_level + 1) * 100
        return next_level_required - self.experience
    
    def get_xp_progress(self):
        current_level = self.get_level()
        total_required = 0
        for lvl in range(1, current_level):
            total_required += lvl * 100
        
        progress = self.experience - total_required
        max_progress = current_level * 100
        return min(int((progress / max_progress) * 100), 100)
    
    def get_activity_data(self, days=365):
        
        today = timezone.now().date()
        start_date = today - timedelta(days=days - 1)
        
        completions = UserChallenge.objects.filter(
            user=self,
            is_completed=True,
            completed_at__date__gte=start_date
        ).values('completed_at__date').annotate(count=models.Count('id'))
        
        activity = {item['completed_at__date']: item['count'] for item in completions}
        
        result = []
        for i in range(days):
            day = start_date + timedelta(days=i)
            result.append({
                'date': day,
                'count': activity.get(day, 0)
            })
        
        return result


    def __str__(self):
        return self.username

class Challenge(models.Model):
    DIFFICULTY_CHOICES = [
        ('easy', 'Easy'),
        ('medium', 'Medium'),
        ('hard', 'Hard')
    ]
    title = models.CharField(max_length = 50)
    description = models.CharField(max_length = 200)
    category = models.CharField(max_length = 50, default = 'coding')
    difficulty = models.CharField(max_length = 10, choices = DIFFICULTY_CHOICES, default = 'medium')
    xp_reward = models.BigIntegerField(default = 10, validators = [MinValueValidator(10), MaxValueValidator(100)])
    by_system = models.BooleanField(default = False) # Tasks from the service developer
    created_by = models.ForeignKey(User, on_delete = models.SET_NULL, null = True, blank = True, related_name = 'created_challenges')

    def __str__(self):
        return self.title

class UserChallenge(models.Model):
    user = models.ForeignKey(User, on_delete = models.CASCADE, related_name = 'challenges')
    challenge = models.ForeignKey(Challenge, on_delete = models.CASCADE)
    completed_at = models.DateTimeField(null = True, blank = True)
    is_completed = models.BooleanField(default = False)

    class Meta:
        unique_together = ('user', 'challenge')
        # We create a combination that should be unique to avoid duplication 
    
    def __str__(self):
        return f'{self.user.username} - {self.challenge.title}'

