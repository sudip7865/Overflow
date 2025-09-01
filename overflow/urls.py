from django.urls import path, include
from django.contrib.auth import views as auth_views
from . import views

#urls for overlow app
app_name = 'overflow'
urlpatterns=[
    path("", views.index, name="index"),
    path('signup/', views.signup, name='signup'),
    path('login/', auth_views.LoginView.as_view(), name='login'),
    path('logout/', views.logout_view, name='logout'),
    path("username/", views.verify_username, name='username'),          #it will verify username in case of new user 
    path("set_filter/", views.set_post_filter, name='filter'),
    #Before create a new user a API will check that username already exists or not
    path('send/', views.send_verify_email, name='send_mail'),   #it will send a confirmation email with verify link
    path('verify_email/', views.email_verify, name='email_verify'),
    path('confirm/<str:token>', views.confirm_token, name='confirm'),
    path('profile/<str:username>', views.user_profile, name='profile'),       #url for user profile
    path('profile/<str:username>/followers/', views.followers, name='followers'),       #url for user profile
    path('profile/<str:username>/followeds/', views.followeds, name='followeds'),       #url for user profile
    path('follow/<str:username>', views.follow, name='follow'),
    path('unfollow/<str:username>', views.unfollow, name='unfollow'),
    path('passkey/', views.set_passkey_cookie, name='set_passkey'),
    path('comment/<int:post_id>/', views.comments, name='comment'),
    path('private/<int:post_id>/', views.make_post_private, name='private_post'),  #private a post
    path('public/<int:post_id>/', views.make_post_public, name='public_post'),  #public post
    path('private_comment/<int:comment_id>/', views.make_comment_private, name='private_comment'),  #private a comment
    path('public_comment/<int:comment_id>/', views.make_comment_public, name='public_comment'),  #private a comment
]
