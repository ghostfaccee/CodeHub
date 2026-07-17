from django import forms
from django.contrib.auth.forms import UserCreationForm
from .models import User, Challenge

class CustomUserCreationForm(UserCreationForm):
    email = forms.EmailField(required=True, label='Email')
    
    class Meta:
        model = User
        fields = ('username', 'email', 'password1', 'password2')
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field_name in self.fields:
            self.fields[field_name].widget.attrs['class'] = 'form-control'
            if field_name == 'username':
                self.fields[field_name].widget.attrs['placeholder'] = 'Think a username'
            elif field_name == 'email':
                self.fields[field_name].widget.attrs['placeholder'] = 'Your@email.com'
            elif field_name == 'password1':
                self.fields[field_name].widget.attrs['placeholder'] = 'Think a password'
            elif field_name == 'password2':
                self.fields[field_name].widget.attrs['placeholder'] = 'Repeat peassword'

class ChallengeForm(forms.ModelForm):
    class Meta:
        model = Challenge
        fields = ('title', 'description', 'category', 'difficulty', 'xp_reward')
        widgets = {
            'description': forms.Textarea(attrs={'rows': 4, 'class': 'form-control'}),
            'title': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Challenge title'}),
            'category': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Example: algorithms, web, python'}),
            'difficulty': forms.Select(attrs={'class': 'form-control'}),
            'xp_reward': forms.NumberInput(attrs={'class': 'form-control', 'min': 1, 'max': 100}),
        }
        labels = {
            'title': 'Title',
            'description': 'Description',
            'category': 'Category',
            'difficulty': 'Difficuty',
            'xp_reward': 'Reward (XP)',
        }
        help_texts = {
            'category': 'Specify the category (example: algorithms, web, python)',
            'xp_reward': 'How much experience can you gain (from 1 to 100)',
        }