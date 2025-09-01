from django.urls import path, include
from django.contrib.auth import views as auth_views
from . import post
from . import user

#urls for overlow app
app_name = 'api'

urlpatterns= [
    #post api
    path('like/', post.like_post, name='like'),
    path('dislike/', post.dislike_post, name='dislike'),
    path('posts/',post.user_posts, name='posts'),
    path('post/<int:post_id>/',post.post_detail, name='post_detail'),
    path('post/',post.new_post, name='new_post'),
    path('comment/',post.new_comment, name='comment'),
    #user api
    path('user/', user.user, name='user'),
    path('follow/', user.follow, name='follow'),
    path('unfollow/', user.unfollow, name='unfollow'),
    path('profile_pic/', user.user_profile_pic, name='profile_pic'),
    path('followers/<str:username>/', user.followers, name='followers'),
    path('followeds/<str:username>/', user.followeds, name='followeds'),
]