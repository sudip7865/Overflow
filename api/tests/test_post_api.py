import json
from django.test import TestCase
from faker import Faker

from . import Base
from overflow.models import CustomUser, Post, Info

# Create test

class TestPostApi(Base, TestCase):
    def setUp(self):
        return super().setUp()
    
    def test_user_posts(self):
        '''test user posts view of post file'''
        user1=self.create_user()
        for i in range(10):
            post1 = self.create_post(user1)
        user = self.create_user()
        pass_key = user.info.generate_pass_key()
        data = {
            'pass_key': pass_key,
            'page': 1,
            'username': user1.username,
        }
        response = self.client.post(
            '/api/v1/posts/',
            json.dumps(data),
            'application/json',
        )
        response_data = response.json()
        #test
        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response_data['posts']), 10)
        self.assertEqual(response_data['username'], user.username)
        self.assertEqual(response_data['author'], user1.username)

    def test_create_new_post(self):
        '''test to create new post using API'''
        url = '/api/v1/post/'
        user = self.create_user()
        pass_key = user.info.generate_pass_key()
        data = {
            'pass_key': pass_key,
            'body': self.fake.text(),
        }
        response = self.client.post(
            url,
            json.dumps(data),
            'application/json',
        )
        # tests
        self.assertEqual(response.status_code, 201)
        self.assertIn('postId', response.json())
        self.assertEqual(response.json()['author'], user.username)


    def test_post_comment(self):
        '''test to create new comment using API'''
        url = '/api/v1/comment/'
        user = self.create_user()   #post author
        user1 = self.create_user()  #will be comment on user post   
        post = self.create_post(user)
        user1_pass_key = user1.info.generate_pass_key()
        data = {
            'pass_key': user1_pass_key,
            'body': self.fake.text(),
            'post_id': post.pk,
        }
        response = self.client.post(
            url,
            json.dumps(data),
            'application/json',
        )

        # tests
        # print('response status code:', response.body)
        self.assertEqual(response.status_code, 201)
        self.assertIn('commentId', response.json())
        self.assertEqual(response.json()['author'], user1.username)
        self.assertEqual(response.json()['body'], data['body'])

    def test_post_detail(self):
        '''test to get post detail using API'''
        url = '/api/v1/post/'
        user = self.create_user()
        post = self.create_post(user)
        user_pass_key = user.info.generate_pass_key()
        data = {
            'pass_key': user_pass_key,
            'post_id': post.pk,
        }
        response = self.client.post(
            url+f'{post.pk}/',
            json.dumps(data),
            'application/json',
        )
        # tests
        self.assertEqual(response.status_code, 200)
        self.assertIn('id', response.json())
        self.assertEqual(response.json()['owner'], user.username)
        self.assertEqual(response.json()['text_body'], post.body)