from faker import Faker
from overflow.models import CustomUser, Post, Info

class Base:
    fake = Faker()
    '''This will provide some function that provide reusable code'''
    def create_user(self):
        '''create a new user'''
        username = self.fake.user_name()
        email = self.fake.email()
        password = email[:4]+'123'
        user =  CustomUser.objects.create_user(username=username, email=email, password=password)        
        user.info = Info.objects.create(user=user, is_verified = True)
        return user
    
    def create_post(self, user):
        '''Create a new Post'''
        return Post.objects.create(body = self.fake.text(), user = user)

