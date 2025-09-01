import os
import json
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_POST
from django.http import JsonResponse
from django.core.paginator import Paginator

from .decorators import verify_pass_key
from .error import unauthorized, not_found, bad_request
from overflow.models import Info, Follow, CustomUser

@csrf_exempt
@require_POST
@verify_pass_key
def user(request):
    '''Return user details.
    data look alike:
    {
        'pass_key': pass_key,
        'username': target_username
    }
    '''
    data = json.loads(request.body)     #json data
    user = Info.find_user(data['pass_key'])
    try:
        target_user = CustomUser.objects.get(username = data['username'])
    except CustomUser.DoesNotExist:
        return not_found('User doesn\'t exists.')
    return JsonResponse(target_user.to_json())



@csrf_exempt
@require_POST
@verify_pass_key
def follow(request):
    '''It will create new records of user follow other user
    data will like:
    {
        pass_key: pass_key,
        username: username 
    }
    '''
    data = json.loads(request.body)     #json data
    try:
        followed = CustomUser.objects.get(username = data['username'])
    except CustomUser.DoesNotExist:
        return not_found('User doesn\'t exists.')
    user = Info.find_user(data['pass_key'])
    follow_ls = Follow.objects.filter(follower = user, followed = followed)
    if len(follow_ls) == 0:        #record doesn't exists
        #So create new records
        follow = Follow.objects.create(follower = user , followed = followed)
    else: #record already exists
        follow = follow_ls[0]
    follow.save()
    response = JsonResponse(
        {
            'follower': follow.follower.username,
            'followed': follow.followed.username,
        }
    )
    response.status_code = 201
    return response
    #user can not be None cause before verify user authentication using decorator

@csrf_exempt
@require_POST
@verify_pass_key
def unfollow(request):
    '''It will delete already exists records of user follow other user
    data will like:
    {
        pass_key: pass_key,
        username: username 
    }
    '''
    data = json.loads(request.body)     #json data
    try:
        followed = CustomUser.objects.get(username = data['username'])
    except CustomUser.DoesNotExist:
        return not_found('User doesn\'t exists.')
    user = Info.find_user(data['pass_key'])
    follow_ls = Follow.objects.filter(follower = user, followed = followed)
    if len(follow_ls) == 0:        #record doesn't exists
        #So bad request
        return bad_request('Records doesn\'t exists.')
    else: #record exists
        #so delete that
        follow = follow_ls[0]
        follow.delete()
    response = JsonResponse(
        {
            'unfollow': True
        }
    )
    return response

@csrf_exempt
@require_POST
@verify_pass_key
def user_profile_pic(request):
    '''It will send user profile picture url'''
    data = json.loads(request.body)     #json data
    user = Info.find_user(data['pass_key'])
    return JsonResponse(
        {
            'profileUrl': user.generate_avatar()
        })

@csrf_exempt
@require_POST
@verify_pass_key
def followers(request, username):
    '''It will send user followers list
    data will like:
    {
    'pass_key': pass_key,
    'page': page_number,    #optional
    }
    '''
    data = json.loads(request.body)     #json data
    try:
        page = int(data['page'])
    except Exception as e:
        page = 1
    user = Info.find_user(data['pass_key'])
    try:        #incase of wrong username
        target_user = CustomUser.objects.get(username = username)
    except CustomUser.DoesNotExist:
        return not_found('User doesn\'t exists.')
    followers_pag = Paginator( Follow.objects.filter(followed = target_user).order_by('pk'), os.environ['FOLLOWERS_PER_API'])
    follows = followers_pag.page(page)
    # print('HEre followers ', target_user.follower.all())
    return JsonResponse(
        {
            'username': target_user.username,
            'followers': [
                follow.follower.username for follow in follows
                ]
        }
    )

@csrf_exempt
@require_POST
@verify_pass_key
def followeds(request, username):
    '''It will send user followers list
    data will like:
    {
    'pass_key': pass_key,
    'page': page_number,    #optional
    }
    '''
    data = json.loads(request.body)     #json data
    try:
        page = int(data['page'])
    except Exception as e:
        page = 1
    user = Info.find_user(data['pass_key'])
    try:        #incase of wrong username
        target_user = CustomUser.objects.get(username = username)
    except CustomUser.DoesNotExist:
        return not_found('User doesn\'t exists.')
    follows_pag = Paginator(Follow.objects.filter(follower = target_user).order_by('pk'), os.environ['FOLLOWERS_PER_API'])
    follows = follows_pag.page(page)
    # print('HEre followers ', target_user.follower.all())
    return JsonResponse(
        {
            'username': target_user.username,
            'followeds': [
                follow.followed.username for follow in follows
                ]
        }
    )