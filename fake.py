#DElete me

from faker import Faker
from overflow.models import CustomUser, Post, Comment, PostInfo, Info, Role
import random

def delete_record():
    pk = input('Enter pk: ')
    u=CustomUser.objects.get(pk=pk)
    u.delete()

def create_fake_post():
    f = Faker()
    user_ids_list = [1, 9, 10]
    user = CustomUser.objects.get(pk = random.choice(user_ids_list))
    p = Post(body = f.text(), user = user)
    p.save()
    return p

def new_comment():
    f = Faker()
    # posts = Post.objects.all()
    users = CustomUser.objects.all()
    c = Comment(
        body = f.text(), 
        # post= random.choice(posts),
        author = random.choice(users),
        )
    c.save()
    return c

def a_comment(user_id:int, post_id:int):
    f = Faker()
    u=CustomUser.objects.get(pk=user_id)
    p=Post.objects.get(pk=post_id)
    c= Comment(body = f.text(), post = p, user = u)
    c.save()
    return c

class A():
    def call(self, name):
        print('Hello from A ', name )

class B(A):
    def call(self, name):
        super().call(name)
        print('Hello from B')

from functools import wraps

def decorator_func(func):
    @wraps(func)
    def wrapper(*args, **kwargs):
        # print('Hello from decorator')
        print('Here was args ', args)
        print('Here was kwargs ', kwargs)
        return func(*args, **kwargs)
    return wrapper

def make_ready_postinfo():
    posts = Post.objects.all()
    for p in posts:
        pi = PostInfo(post = p)
        pi.save()
    
def delete_all_postinfo():
    for p in PostInfo.objects.all():
        p.delete()
    print('Success.')

def new_postinfo(num:int = 1 ):
    f = Faker()
    users = [u for u in CustomUser.objects.all()]
    posts = [p for p in Post.objects.all()]
    for i in range(num):
        pass

import logging

logger = logging.getLogger(__name__)
logging.basicConfig(
    filename='example.log',
    encoding='utf-8',
    level=logging.DEBUG,
    format='%(asctime)s-%(levelname)s: %(message)s'
    )
logger.warning("Watch Out.")
logger.debug('Here debug data.')


def set_user_role():
    for info in Info.objects.all():
        if info.is_verified:
            info.role = Role.objects.get(default=True)
            info.save()
        else:
            print('User not verified ', info.user.username)

def set_role_to_info():
    for info in Info.objects.all():
        print(f'user : {info.user.username} role {info.role}')
        if info.role is None:
            if info.user.username == 'robin':
                info.role = Role.objects.get(pk=3)
            else:
                info.role = Role.objects.get(default = True)
            info.save()
    print('Got success.')


