from django.test import TestCase, Client
from faker import Faker

from . import  Base
from overflow.models import CustomUser

# Create your tests here.
class MainViewTest(Base, TestCase):
    '''All view test'''
    def setUp(self):
        super().setUp()  # run setUp method from Base class
        self.client = Client()
        
        
    def test_index(self):
        res = self.client.get('/main/')
        #tests
        self.assertEqual(res.status_code, 200)
        self.assertTemplateUsed(res, 'main/index.html')
    
    def test_signup(self):
        username = self.fake.user_name()
        email = self.fake.email()
        password = email[:4]+'123'
        
        #create new user
        # print('email : ', email)
        res = self.client.post('/main/signup/', {
            'username': username,
            'email': email,
            'password': password})
        #tests
        self.assertEqual(res.status_code, 302)
        
        #test already exists user
        res = self.client.post('/main/signup/', {
            'username': username,
            'email': email,
            'password': password})
        
        # tests        
        self.assertEqual(res.status_code, 200)

    def test_login(self):
        '''Test login view'''
        user = self.create_user()
        response = self.client.post('/main/login/', {
            'username': user.username,
            'password': user.email[:4]+'123',
        })
        self.assertEqual(response.status_code, 302)
        self.assertRedirects(response, '/main/passkey/', 302, 302) #after login it redirect pass_key view
        self.assertTrue(response.wsgi_request.user.is_authenticated)

    def test_user_profile(self):
        '''Test user_profile view'''
        user = self.create_user()
        res = self.client.get(f'/main/profile/{user.username}')

        #tests
        self.assertEqual(res.status_code,200)
        self.assertTemplateUsed(res,'main/user.html')




