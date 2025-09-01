import json
import os
from django.shortcuts import render
from django.views.decorators.http import require_POST
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.core.paginator import Paginator

from overflow.models import Info, Post, PostInfo, CustomUser, Comment, Follow, Permission
from .decorators import verify_pass_key
from .error import unauthorized, not_found
# Create your views here.

@csrf_exempt
@require_POST
@verify_pass_key
def user_posts(request):
    '''data will like:
    {
    'pass_key': pass_key,
    'page': page_number,    #optional
    'username': post_owner_username,
    }'''
    data = json.loads(request.body)  #json data
    try:
        page = int(data['page'])
    except Exception as e:
        page = 1
    user = Info.find_user(data['pass_key'])
    post_owner = CustomUser.objects.get(username = data['username'])
    p = Paginator(Post.objects.all()[::-1], per_page = int(os.environ['POST_PER_API'])) # all posts for moderator user only
    posts = p.page(page)    #all post for page
    post_list = list()
    for post in posts:
        post_list.append(post.to_json())

    return JsonResponse({
        'username': user.username,
        'author': post_owner.username,
        'posts': post_list,
        'count': posts.paginator.count,
        'next': posts.next_page_number() if posts.has_next() else None,
        'previous': posts.previous_page_number() if posts.has_previous() else None,
    })

@csrf_exempt
@require_POST
@verify_pass_key
def new_post(request):
    '''It will create new post
    data will like:
    {
        'pass_key': pass_key,
        'body': post_body,
    }
    '''
    data = json.loads(request.body)     #json data
    user = Info.find_user(data['pass_key'])
    post = Post.objects.create(user=user, body=data['body'])
    post.save()
    response = JsonResponse({
        'postId': post.pk,
        'body': post.body,
        'author': post.user.username,
        'timestamp': post.timestamp.strftime('%Y-%m-%d %H:%M:%S'),
    })
    response.status_code = 201
    return response


@csrf_exempt
@require_POST
@verify_pass_key
def like_post(request):
    '''It will like post'''
    data = json.loads(request.body)     #json data
    user = Info.find_user(data['pass_key'])
    if not Post.is_valid(data['post_id']):  #post not found
        return not_found('Post not found.')
    post = Post.objects.get(pk=data['post_id'])
    try:
        pinfo = PostInfo.objects.filter(user = user, post = post)    #postinfo records already exists
        if len(pinfo) == 0:
            raise PostInfo.DoesNotExist
        pinfo = pinfo[0]
    except PostInfo.DoesNotExist :  #when records not exists so create one
        pinfo = PostInfo.objects.create(user = user, post = post)
    if pinfo.like:  #if like by user then remove like
        pinfo.like = False
        # pinfo.dislike
    else:   # if not like by user then like post
        pinfo.like = True
    pinfo.save()
    return JsonResponse({
        'postId': pinfo.post.pk,
        'like': pinfo.like
    }, status=202)
    # response.status_code = 204
    # return response

@csrf_exempt
@require_POST
@verify_pass_key
def dislike_post(request):
    '''It will like post'''
    data = json.loads(request.body)     #json data
    user = Info.find_user(data['pass_key'])
    if user is None:        #pass_key was not valid
        return unauthorized('User not valid.')
    if not Post.is_valid(data['post_id']):  #post not found
        return not_found('Post not found.')
    post = Post.objects.get(pk=data['post_id'])
    try:
        pinfo = PostInfo.objects.filter(user = user, post = post)    #postinfo records already exists
        if len(pinfo) == 0:
            raise PostInfo.DoesNotExist
        pinfo = pinfo[0]
    except PostInfo.DoesNotExist :  #when records not exists so create one
        pinfo = PostInfo.objects.create(user = user, post = post)
    if pinfo.dislike:  #if dislike by user then remove like
        pinfo.dislike = False
    else:   # if not disike by user then like post
        pinfo.dislike = True
    pinfo.save()
    return JsonResponse({
        'postId': pinfo.post.pk,
        'dislike': pinfo.dislike
    }, status=202)


@csrf_exempt
@require_POST
@verify_pass_key
def new_comment(request):
    '''Add new comment to a post
    required data like:
    {
    'pass_key': pass_key,
    'post_id': post_id,
    'comment': comment_body,
    }
    '''
    data = json.loads(request.body)     #json data
    user = Info.find_user(data['pass_key'])
    if not Post.objects.filter(pk=data['post_id']).exists():  #post not found
        return not_found('Post not found.')
    post = Post.objects.get(pk=data['post_id'])
    new_comment = Comment.objects.create(author = user, post = post, body = data['body'])
    new_comment.save()
    response = JsonResponse({
        'commentId': new_comment.pk,
        'body': new_comment.body,
        'author': new_comment.author.username,
        'postId': new_comment.post.pk,
        'created_at': new_comment.timestamp.strftime('%Y-%m-%d %H:%M:%S'),
    })
    response.status_code = 201
    return response


@csrf_exempt
@require_POST
@verify_pass_key
def post_detail(request, post_id):
    '''it will return detail of a post'''
    data = json.loads(request.body)     #json data
    user = Info.find_user(data['pass_key'])
    if not Post.objects.filter(pk=post_id).exists():  #post not found
        return not_found('Post not found.')
    post = Post.objects.get(pk=post_id)
    return JsonResponse(
        post.to_json(),
        status=200,
    )