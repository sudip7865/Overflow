import os
from django.contrib import messages
from django.contrib.auth import logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.core.mail import send_mail
from django.core.paginator import Paginator
from django.http import JsonResponse, Http404, HttpResponse
from django.shortcuts import render, redirect
from django.template.loader import render_to_string
from django.urls import reverse
from django.views.decorators.http import require_POST

from project.forms import RegisterForm, PostForm
from .models import CustomUser, Info, Post, PostInfo, Comment, Follow, Permission
from .decorator import verified_user

# Create your views here.

@require_POST
def verify_username(request):
    #It will verfy if username exists or not and return json file base on it
    username = request.POST['username']
    return JsonResponse({'exists': CustomUser.is_exists_username(username)})

def index(request):
    # print('Here got ', request.GET.get('type', 'all'))
    try:
        page = int(request.GET['page'])
    except Exception as e:
        page = 1
    #verify part
    need_to_verify=True
    filter = request.COOKIES.get('filter', 'all')
    if request.user.is_authenticated:
        if not request.user.info.is_verified:
            need_to_verify = False
        current_user = CustomUser.objects.get(pk=request.user.pk)
    if request.user.is_authenticated and request.user.info.role.has_permission(Permission.MODERATE):
        if filter == 'all': #all posts
            p = Paginator(Post.objects.all()[::-1], per_page = int(os.environ['POST_PER_PAGE'])) # all posts for moderator user only
        else:   #only followed posts
            p = Paginator(current_user.followed_posts(), per_page = int(os.environ['POST_PER_PAGE'])) # followed posts for moderator user only

    else:
        if filter == 'all': #all posts
            p = Paginator(Post.objects.filter(public=True).all()[::-1], per_page = int(os.environ['POST_PER_PAGE'])) # all posts for moderator user only
        else:   #only followed posts
            p = Paginator(current_user.followed_posts(public=True), per_page = int(os.environ['POST_PER_PAGE'])) # all posts for moderator user only
    profile_pic_url = None
    if request.user.is_authenticated:   #add like and dislike variable for user
        posts = PostInfo.add_like_dislike(p.page(page), user=request.user)
        profile_pic_url = CustomUser.objects.get(pk=request.user.pk).generate_avatar()
    else:
        posts = PostInfo.add_like_dislike(p.page(page), user=None)
    post_form = PostForm(request.POST)
    current_user = request.user
    if post_form.is_valid() and current_user.is_authenticated:
        post_body = post_form.cleaned_data['post']
        post = Post.objects.create(
            body = post_body,
            user = current_user,
        )
        post.save()
        return redirect('overflow:index')
    else:
        post_form = PostForm()
    #is user moderator or not
    try:
        moderator = request.user.info.role.has_permission(Permission.MODERATE)
    except Exception as e:
        moderator = False
    # print('Here was session ', request.session['usernam'])
    response =  render(request, "main/index.html", {
        'verify': need_to_verify,
        'post_form': post_form,
        'posts': posts,
        'profile_pic_url': profile_pic_url,
        'moderator': moderator,
        })
    return response

@login_required
def set_post_filter(request):
    '''This will set a cookie for post filter
    by default it will be 'False' this mean 
    all post will show True mean only followed user post will show'''
    response = redirect('overflow:index')
    value = request.GET.get('type', 'all')
    if request.COOKIES.get('filter') is None:
        if value not in ['all', 'follow']:        #in case any other value gotten
            value = 'all'
    response.set_cookie('filter', value)
    return response


def signup(request):
    if request.method == 'POST':
        form = RegisterForm(request.POST)
        if form.is_valid():
            username = form.data['username']
            email = form.data['email']
            password = form.data['password']
            if not CustomUser.is_exists_username(username):
                if len(User.objects.filter(email = email)) == 0:
                    # email not exists 
                    #create new user record later it will verify useing email verifiction
                    u = CustomUser.objects.create_user(username=username, email=email, password=password)
                    # info = Info(user = u)
                    u.create_info()       #it will create user info
                    u.save()
                    # info.save()
                    messages.success(request, "Register complete.")
                    return redirect('overflow:index')
            messages.info(request,'Please check your email or username.')
    form=RegisterForm()
    return render(request, 'registration/signup.html', {'form': form})


def user_profile(request, username):      #user profile 
    try:
        profile_user = CustomUser.objects.get(username = username)
    except CustomUser.DoesNotExist:
        return Http404()
    try:
        page = int(request.GET['page'])
    except Exception as e:
        page = 1
    if request.user.is_authenticated:
        # follow_ls = Follow.objects.filter(followed = profile_user, follower = request.user)
        follow = Follow.objects.filter(followed = profile_user, follower = request.user).exists()

    else:
        follow = False  #user not authenticated
         #user not followed profile_user
        # if len(follow_ls) > 0:  #length of follow_ls must be 1 not 0 if user followed profile_user
        #     follow = False  #user already follow profile_user
    p = Paginator(Post.objects.filter(user=profile_user)[::-1], per_page = int(os.environ['POST_PER_PAGE']))
    posts = p.page(page)
    try:    #user is moderator or not
        moderator = request.user.info.role.has_permission(Permission.MODERATE)
    except Exception as e:
        moderator = False
    return render(request, 'main/user.html', {
        's_user': profile_user,
        'profile_url': profile_user.generate_avatar(),
        'posts': posts,
        'follow': not follow,
        'follower': Follow.objects.filter(followed = profile_user).count(),
        'following': Follow.objects.filter(follower = profile_user).count(),
        'moderator': moderator,
    })

def comments(request, post_id):
    try:
        post = Post.objects.get(pk=post_id)
    except Post.DoesNotExist:
        return Http404()
    try:
        page = int(request.GET['page'])
    except Exception as e:
        page = 1
    current_user = request.user
    if current_user.is_authenticated:
        post = PostInfo.add_like_dislike([post], request.user)[0]
    comment_form = PostForm(request.POST)
    if comment_form.is_valid() and current_user.is_authenticated:
        comment_body = comment_form.cleaned_data['post']
        comment = Comment.create_new_comment(
            body = comment_body,
            post = post,
            author = current_user,
        )
        comment.save()
        return redirect('overflow:comment', post.pk)
    else:
        comment_form = PostForm()
    try:    #user is moderator or not
        moderator = request.user.info.role.has_permission(Permission.MODERATE)
    except Exception as e:
        moderator = False
    if request.user.is_authenticated and request.user.info.role.has_permission(Permission.MODERATE):
        c = Paginator(Comment.objects.filter(post=post).all()[::-1], per_page = int(os.environ['POST_PER_PAGE'])) # all posts for moderator user only
    else:
        c = Paginator(Comment.objects.filter(public=True, post=post).all()[::-1], per_page = int(os.environ['POST_PER_PAGE'])) # all posts for moderator user only
    # c = Paginator(Comment.objects.filter(post = post).all()[::-1], per_page = int(os.environ['POST_PER_PAGE']))
    comments = c.page(page)
    return render(request, 'main/comment.html', {
        'post': post,
        'comments': comments,
        'comment_form': comment_form,
        'moderator': moderator
    })
    

@login_required
def logout_view(request):
    response = redirect('overflow:index')
    if request.COOKIES.get('pass_key') is not None:
        response.delete_cookie('pass_key')
    logout(request)
    messages.success(request, 'You are successfully loged out.')
    return response


@login_required
def send_verify_email(request):
    # print('**********Here ', request.user.pk)
    current_user = CustomUser.objects.get(pk=request.user.pk)
    if current_user.info.is_verified:         #user not verify their email
        messages.success('You already confirm your email.')
        return redirect('overflow:index')    
    token = current_user.generate_confirmation_token()
    url = request.build_absolute_uri(reverse('overflow:confirm', args=[token]))
    content=render_to_string('email/email.txt',
                            {'url': url})
    print('Here was url ', url)
    send_mail('Confirmation', content, os.environ['email'],
              [current_user.email])
    messages.success(request, 'A confirmation eamil send to email.')
    return redirect('overflow:index')

@login_required
def confirm_token(request, token):
    # print('token :', token)
    current_user = CustomUser.objects.get(pk=request.user.pk)
    if current_user.verify_confirmation_token(token):    #check user is_verified is True or not
        messages.success(request, 'Account verification complete.')
        return redirect('overflow:index')
    messages.success(request, 'Account verification complete.')
    return redirect('overflow:index')

@login_required
def set_passkey_cookie(request):
    '''It will check cookie already exists or not 
    after that perform action'''
    response = redirect('overflow:index')
    if request.COOKIES.get('pass_key') is not None: 
        # already cookie exists 
        return response
    # print(request.COOKIES['pass_key'])
    days = lambda day: 60*60*24*day
    response.set_cookie('pass_key', request.user.info.generate_pass_key(), max_age=days(day=30))
    # response.set_cookie('name', 'Richi')
    return response


@login_required
def follow(request, username):
    current_user = request.user
    try:
        followed = CustomUser.objects.get(username=username)
    except CustomUser.DoesNotExist:
        messages.error('Folowed user Does not exists')
        return redirect('overflow:index')
    follow_ls = Follow.objects.filter(followed = followed, follower = current_user)
    if len(follow_ls) == 0:
        follow = Follow.objects.create(follower = current_user, followed = followed)
        follow.save()
    return redirect('overflow:profile', followed.username)
    # return HttpResponse(f'Hello World {username}')


@login_required
def unfollow(request, username):
    current_user = request.user
    try:
        followed = CustomUser.objects.get(username=username)
    except CustomUser.DoesNotExist:
        messages.error('Folowed user Does not exists')
        return redirect('overflow:index')
    follow_ls = Follow.objects.filter(followed = followed, follower = current_user)
    if len(follow_ls) == 1:
        follow = follow_ls[0]
        follow.delete()
    return redirect('overflow:profile', followed.username)

@login_required
def followers(request, username):
    '''It will return all followers of a user'''
    current_user = CustomUser.objects.get(username=request.user.username)
    try:
        profile_user = CustomUser.objects.get(username = username)
    except CustomUser.DoesNotExist:
        return Http404()
    try:
        page = int(request.GET['page'])
    except Exception as e:
        page = 1
    followers_pag = Paginator(
        Follow.objects.filter(followed = profile_user).all()[::-1],
        per_page = int(os.environ['POST_PER_PAGE'])
    )
    followers = followers_pag.page(page)
    follow = Follow.objects.filter(followed = profile_user, follower = request.user).exists()
    # follow_records = Follow.objects.filter(followed = profile_user)
    return render(request, 'main/followers.html', {
        's_user': profile_user,
        'profile_url': profile_user.generate_avatar(),
        'follow': not follow,
        'follower': Follow.objects.filter(followed = profile_user).count(),
        'following': Follow.objects.filter(follower = profile_user).count(),
        'follows': followers,

    })

@login_required
def followeds(request, username):
    '''It will return users whom profile user follow'''
    current_user = CustomUser.objects.get(username=request.user.username)
    try:
        profile_user = CustomUser.objects.get(username = username)
    except CustomUser.DoesNotExist:
        return Http404()
    try:
        page = int(request.GET['page'])
    except Exception as e:
        page = 1
    followers_pag = Paginator(
        Follow.objects.filter(follower = profile_user).all()[::-1],
        per_page = int(os.environ['POST_PER_PAGE'])
    )
    followers = followers_pag.page(page)
    follow = Follow.objects.filter(followed = profile_user, follower = request.user).exists()
    # follow_records = Follow.objects.filter(followed = profile_user)
    return render(request, 'main/followeds.html', {
        's_user': profile_user,
        'profile_url': profile_user.generate_avatar(),
        'follow': not follow,
        'follower': Follow.objects.filter(followed = profile_user).count(),
        'following': Follow.objects.filter(follower = profile_user).count(),
        'follows': followers,
    })

@login_required
def make_post_private(request, post_id):       
    '''This view for moderators that will make a post private'''
    if not request.user.info.role.has_permission(Permission.MODERATE):
        #user is not moderator
        return Http404
    try:
        post = Post.objects.get(pk=post_id)
    except Post.DoesNotExist:   
        return Http404()    #post not found
    post.public = False     #make post private
    post.save()
    messages.success(request, 'Post is now Private.')
    # print(dir('Here was request ', dir(request)))
    return redirect('overflow:index')

@login_required
def make_post_public(request, post_id):       
    '''This view for moderators that will make a post private'''
    if not request.user.info.role.has_permission(Permission.MODERATE):
        #user is not moderator
        return Http404
    try:
        post = Post.objects.get(pk=post_id)
    except Post.DoesNotExist:   
        return Http404()    #post not found
    post.public = True  #make post public
    post.save()
    messages.success(request, 'Post is now public.')
    # print(dir('Here was request ', dir(request)))
    return redirect('overflow:index')


@login_required
def make_comment_private(request, comment_id):       
    '''This view for moderators that will make a post private'''
    if not request.user.info.role.has_permission(Permission.MODERATE):
        #user is not moderator
        return Http404
    try:
        comment = Comment.objects.get(pk=comment_id)
    except Comment.DoesNotExist:   
        return Http404()    #post not found
    comment.public = False     #make post private
    comment.save()
    messages.success(request, 'Comment is now Private.')
    # print(dir('Here was request ', dir(request)))
    return redirect('overflow:comment', comment.post.pk)


@login_required
def make_comment_public(request, comment_id):
    '''This view for moderators that will make a post private'''
    if not request.user.info.role.has_permission(Permission.MODERATE):
        #user is not moderator
        return Http404
    try:
        comment = Comment.objects.get(pk=comment_id)
    except Comment.DoesNotExist:   
        return Http404()    #comment not found
    comment.public = True     #make comment private
    comment.save()
    messages.success(request, 'Comment is now Public.')
    # print(dir('Here was request ', dir(request)))
    return redirect('overflow:comment', comment.post.pk)


def email_verify(request):
    return render(request, 'registration/verify.html')

    