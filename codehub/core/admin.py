from django.contrib import admin

from .models import User, UserChallenge, Challenge

admin.site.register(User)
admin.site.register(UserChallenge)
admin.site.register(Challenge)
