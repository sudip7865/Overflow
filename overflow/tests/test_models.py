from django.test import TestCase
from faker import Faker

from overflow.models import CustomUser, Info, Post, PostInfo, Follow
from . import Base

class CustomUserTest(Base,TestCase):
    def setUp(self):
        # self.fake = Faker()     #for in case when required dumy data
        return super().setUp()  # run setUp method from Base class

    def test_user_confirmation_token(self):
        username = self.fake.user_name()
        email = self.fake.email()
        password = email[:4]+'123'
        u = CustomUser.objects.create_user(username=username, email=email, password=password)
        u.create_info()       #creating info for user

        #test
        self.assertFalse(u.info.is_verified)
        
        token = u.generate_confirmation_token()

        self.assertTrue(u.verify_confirmation_token(token))

class InfoTest(TestCase):
    def setUp(self):
        self.fake = Faker()

    def test_check_user_passkey(self):
        user = CustomUser.objects.create_user(
            username= self.fake.user_name(),
            email = self.fake.email())
        
        user.create_info() #create user info

        pass_key = user.info.generate_pass_key()
        invaild_pass_key = pass_key+'X'
        # print('Here was pass key ', pass_key)
        
        #tests
        self.assertTrue(Info.verify_pass_key(pass_key))
        self.assertFalse(Info.verify_pass_key(invaild_pass_key))
        
class PostTest(Base, TestCase):

    def test_like_by(self):
        #create a users
        user = self.create_user()
        user1 = self.create_user()

        # create a post 
        post = self.create_post(user)

        #create dummy postinfo with like
        pinfo = PostInfo.objects.create(like = True, post = post, user = user)

        # test 
        self.assertTrue(post.like_by(user))
        self.assertFalse(post.like_by(user1))

    def test_dislike_by(self):
        #create a users
        user = self.create_user()
        user1 = self.create_user()
        post = self.create_post(user1)   #create a new post
        #create dummy postinfo with dislike
        pinfo = PostInfo.objects.create(dislike = True, post = post, user = user1)

        # test 
        self.assertTrue(post.dislike_by(user1))
        self.assertFalse(post.dislike_by(user))

    def test_is_valid(self):
        '''test is_valid static method'''
        user = self.create_user()
        post = self.create_post(user)
        pk = 0     #id was integer with start from 1
        
        #tests
        self.assertFalse(Post.is_valid(pk)) #return False
        self.assertTrue(Post.is_valid(post.pk)) #return True
        

class PostInfoTest(TestCase):
    def setUp(self):
        self.fake = Faker()  

