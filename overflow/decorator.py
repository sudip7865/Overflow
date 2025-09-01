from functools import wraps
from django.contrib import messages
from django.shortcuts import redirect, render

from .models import CustomUser

def verified_user(func):
    @wraps(func)
    def wrapper_is_verified_user(*args, **kwargs):
        request = args[0]
        if request.user.is_authenticated:
            current_user = CustomUser.objects.get(username=request.user.username)
            if current_user.info.is_verified:
                return func(*args, **kwargs)
            else:
                messages.error(request, 'You must verify your email before accessing this page.')
                return redirect('overflow:index')
            # print('User is not verified.', current_user.username)
    # messages.error(request, 'You must verify your email before accessing this page.')
    return wrapper_is_verified_user
            #user not verified, redirect to verification page
