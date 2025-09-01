import json
from django.test import TestCase
from faker import Faker


from . import Base
from overflow.models import Follow

#Create test
class TestUserApi(Base, TestCase):
    def setUp(self):
        return super().setUp()

    def test_follow_and_unfollow(self):
        '''test follow view of user file'''
        user = self.create_user()   #user who follow
        user1 = self.create_user()     #who followed 
        
        user_pass_key = user.info.generate_pass_key()

        data = {
            'pass_key': user_pass_key,
            'username': user1.username,
        }

        #test
        response = self.client.post(
            '/api/v1/follow/',
            json.dumps(data),
            'application/json',
        )

        self.assertEqual(response.status_code, 201)

        #unfollow test
        user2=self.create_user()

        #unfollow tests
        #user and user2 have no connection so unfollow
        #will raise error
        data = {
            'pass_key': user_pass_key,
            'username': user2.username,
        }

        response = self.client.post(
            '/api/v1/unfollow/',
            json.dumps(data),
            'application/json',
        )

        data1 = {
            'pass_key': user_pass_key,
            'username': user1.username,
        }

        response1 = self.client.post(
            '/api/v1/unfollow/',
            json.dumps(data1),
            'application/json',
        )

        #tests
        self.assertEqual(response.status_code, 400)  #not exists record
        self.assertIn('Bad Request',response.text)
        self.assertEqual(response1.status_code, 200)   #exists record
        self.assertIn('unfollow',response1.text)

    def test_user_profile_pic(self):
        '''test for user_profile_pic api'''
        user=self.create_user()
        pass_key = user.info.generate_pass_key()
        data = {
            'pass_key': pass_key,
        }
        response = self.client.post(
            '/api/v1/profile_pic/',
            json.dumps(data),
            'application/json',
        )

        #test
        self.assertEqual(response.status_code, 200)
        self.assertIn('profileUrl', response.json())

    def test_followers(self):
        '''test for followers api view'''
        user = self.create_user()
        user1 = self.create_user()
        user2 = self.create_user()

        f = Follow.objects.create(follower=user1, followed=user)
        f1 = Follow.objects.create(follower=user2, followed=user)

        pass_key = user.info.generate_pass_key()

        url = f'/api/v1/followers/{user.username}/'
        data = {
            'pass_key': pass_key,
            'page': 1
        }
        response = self.client.post(
            url,
            json.dumps(data),
            'application/json',
        )
        #test  
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()['username'], user.username)
        self.assertEqual(len(response.json()['followers']), 2)
        # self.assertEqual(response.json()['users'][0]['username'], user1.username)
        self.assertIn(user1.username, response.json()['followers'])

    def test_followeds(self):
        '''test for followers api view'''
        user = self.create_user()
        user1 = self.create_user()
        user2 = self.create_user()

        f = Follow.objects.create(follower=user1, followed=user)
        f1 = Follow.objects.create(follower=user1, followed=user2)

        pass_key = user.info.generate_pass_key()

        url = f'/api/v1/followeds/{user1.username}/'
        data = {
            'pass_key': pass_key,
            'page': 1
        }
        response = self.client.post(
            url,
            json.dumps(data),
            'application/json',
        )
        #test  
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()['username'], user1.username)
        self.assertEqual(len(response.json()['followeds']), 2)
        # self.assertEqual(response.json()['users'][0]['username'], user1.username)
        self.assertIn(user.username, response.json()['followeds'])

    def test_user(self):
        '''test user api view'''
        user = self.create_user()
        
        pass_key = user.info.generate_pass_key()
        url = f'/api/v1/user/'
        data = {
            'pass_key': pass_key,
            'username': user.username
        }
        response = self.client.post(
            url,
            json.dumps(data),
            'application/json',
        )
        #tests
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()['username'], user.username)
        self.assertEqual(response.json()['email'], user.email)

