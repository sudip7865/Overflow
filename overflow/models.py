import os
import hashlib
import bleach
import random
import datetime
from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone
from itsdangerous.url_safe import URLSafeSerializer as Serializer
from itsdangerous import exc
from markdown import markdown

from overflow import logger

# Create your models here.
class Permission:
    FOLLOW = 1
    COMMENT = 2
    WRITE = 4
    MODERATE = 8
    ADMIN = 16

class Role(models.Model):
    name = models.CharField()
    default = models.BooleanField(default=False)
    permissions = models.IntegerField()

    @staticmethod
    def insert_roles():
        roles = {
        'User': [Permission.FOLLOW, Permission.COMMENT, Permission.WRITE],
        'Moderator': [Permission.FOLLOW, Permission.COMMENT,
        Permission.WRITE, Permission.MODERATE],
        'Administrator': [Permission.FOLLOW, Permission.COMMENT,
        Permission.WRITE, Permission.MODERATE,
        Permission.ADMIN],
        }
        default_role = 'User'
        for r in roles:
            try:
                role=Role.objects.get(name= r)
            except Role.DoesNotExist as e:
                role = Role(name = r)
            role.reset_permission()
            for perm in roles[r]:
                role.add_permission(perm)
            role.default = (role.name == default_role)
            role.save()

    def reset_permission(self):
        '''It will reset permission of role'''
        self.permissions = 0

    def has_permission(self, perm):
        return self.permissions & perm == perm
    
    def add_permission(self, perm):
        if not self.has_permission(perm):
            self.permissions += perm

    def __str__(self):
        return self.name
    
    def __repr__(self):
        return f'<id:{self.id}> <name: {self.name}> <permissions: {self.permissions}>'

class CustomUser(User):

    class Meta:
        proxy = True

    def create_info(self):
        '''It will chenck have user info or not and manage base on it'''
        try:
            info = self.info
        except CustomUser.info.RelatedObjectDoesNotExist:
            info =Info(user = self)
            info.save()
            # print('I got it')
        return info

    @staticmethod
    def is_exists_username(username):
        '''If username does not exists then retun Fasle or
        return True'''
        try:
            CustomUser.objects.get(username = username)
            return True
        except User.DoesNotExist as e:
            return False

    def generate_confirmation_token(self)->str:
        '''This will generate confirmation token '''
        s=Serializer(os.environ['SECRET_KEY'], salt='rock_salt')
        return s.dumps({'confirm_id': self.pk})
    
    def verify_confirmation_token(self, token)->bool:
        '''Check that is it same user or not and return boo'''
        s=Serializer(os.environ['SECRET_KEY'], salt='rock_salt')
        data = s.loads(token)
        if self.pk == data['confirm_id']:
            self.info.is_verified = True
            self.info.save()
            return True
        return False

    def generate_avatar(self):
        '''This will generate avatar for user using gravatar.com'''
        hash_email = hashlib.sha256(self.email.encode('utf-8')).hexdigest()
        default = 'monsterid'
        return f'https://gravatar.com/avatar/{hash_email}?d={default}'
    def to_json(self)->dict:
        '''return json format dict'''
        return {
            # 'id': self.id,
            'username': self.username,
            'email': self.email,
            'avatar': self.generate_avatar(),
            'followers': Follow.objects.filter(followed = self).count(),
            'followeds': Follow.objects.filter(follower = self).count(),
            # 'last_seen': 
        }
    
    def followers(self):
        '''Return all followers of a user'''
        return Follow.objects.filter(followed=self).all()
    
    def followeds(self):
        '''Return all followed users of a user'''
        return Follow.objects.filter(follower=self).all()
    
    def followed_posts(self, public=None):
        '''Return all followed posts of users whom user followed
        public should be Boolean or None. If None then return all posts of followed users,'''
        if public is None:   #return all posts of without check pulic status
            return Post.objects.filter(user__in = [u.followed for u in self.follower.all()]).order_by('-timestamp')
        else:   #return only public posts of followed users
            return Post.objects.filter(user__in = [u.followed for u in self.follower.all()], public=public).order_by('-timestamp')


class Info(models.Model):
    user = models.OneToOneField(
        CustomUser,
        on_delete=models.CASCADE,
    )
    is_verified = models.BooleanField(default=False)
    pass_key = models.CharField(max_length=1000, null=True)
    pass_key_birth = models.DateTimeField(null= True)         #date time when auth_token created
    role = models.ForeignKey(
        Role,
        on_delete=models.CASCADE,
        null=True
    )
    
    def generate_pass_key(self)->str:
        '''This will generate pass key with 30 days life'''
        if self.pass_key is not None:
            return self.pass_key
        s=Serializer(os.environ['SECRET_KEY'], salt='post')
        random_key = lambda : chr(random.randint(0, 500))+chr(random.randint(0, 500))
        pass_key = s.dumps({'id': self.user.pk,
                            'mail': self.user.email,
                            'random_key': random_key()})
        self.pass_key = pass_key
        self.pass_key_birth = timezone.localtime()
        self.save()
        return pass_key
    
    @staticmethod
    def verify_pass_key(key)->bool:
        s=Serializer(os.environ['SECRET_KEY'], salt='post')
        try:
            data = s.loads(key)
            user = CustomUser.objects.get(pk = data['id']) #user found
            if user.email == data['mail']:      #user email also match
                return True
        except (CustomUser.DoesNotExist, exc.BadSignature) as e:        #user does not exists
            logger.error('Error in verifying pass_key from line 150 models.py ', exc_info=True)
            pass
        return False
    
    @staticmethod
    def find_user(pass_key:str):
        '''return user after decoding pass_key'''
        s=Serializer(os.environ['SECRET_KEY'], salt='post')
        try:
            data = s.loads(pass_key)
            # logger.debug('from line 151 ', pass_key)
            user = CustomUser.objects.get(pk=data['id'])
            if user.email == data['mail']:
                return user
        except (exc.BadSignature, CustomUser.DoesNotExist) as e:
            pass
        return None

    def is_expire(self)->bool:
        '''This will check  where pass key is exire or not'''
        _30_days = self.pass_key_birth + datetime.timedelta(days=30)
        if self.pass_key_birth < _30_days:      #not out of date
            return False
        return True #out of date

    def __str__(self):
         return f'{self.user.username}\t\t - \t\t {'Verified' if self.is_verified else "Not Verified"}\t\t - \t\t {self.role.name if self.role else 'No Role'}'
    def __repr__(self):
        return f'<User: {self.user.username}> <verified: {self.is_verified}>'
    

class Post(models.Model):
    body = models.CharField(max_length=700, null=False)
    timestamp = models.DateTimeField(default=timezone.localtime())
    body_html = models.CharField(max_length=800)
    public = models.BooleanField(default=True)
    user = models.ForeignKey(
        CustomUser,
        on_delete=models.CASCADE
    )

    def set_body_html(self):
        '''This will apply sanitizing on makdown text'''
        allowed_tags = ['a', 'abbr', 'acronym', 'b', 'blockquote', 'code',
        'em', 'i', 'li', 'ol', 'pre', 'strong', 'ul',
        'h1', 'h2', 'h3', 'p']
        self.body_html = bleach.linkify(bleach.clean(
        markdown(self.body, output_format='html'),
        tags=allowed_tags, strip=True))

    def like_by(self, user: CustomUser)->bool:
        '''It will check that current post like by a user or not'''
        # print('User id ', user.pk)
        if len(self.postinfo_set.filter(user = user, like = True)) == 1:
            return True
        return False
    
    def dislike_by(self, user: CustomUser)->bool:
        '''It will check that current post dislike by a user or not'''
        # print('User id ', user.pk)
        if len(self.postinfo_set.filter(user = user, dislike = True)) == 1:
            return True
        return False

    def likes(self):
        '''This will return all liked records'''
        return self.postinfo_set.filter(like=True)
    
    def dislikes(self):
        '''This will return all disliked records'''
        return self.postinfo_set.filter(dislike=True)
    

    @staticmethod
    def is_valid(id:int)->bool:
        '''It will check that post with id
        is valid or not and return boolean value base on it'''
        try:
            p = Post.objects.get(pk=id)
            return True
        except Post.DoesNotExist as e:
            pass
        return False

    def save(self, *args, **kwargs):
        self.set_body_html()            #it set body_html before save body
        super().save(*args, **kwargs)
    
    def to_json(self)->dict:
        '''This will convert post model object to json'''
        return {
            'id': self.pk,
            'body': self.body_html,
            'text_body':self.body,
            'timestamp': self.timestamp.strftime("%Y:%m:%d %H:%M:%S"),
            'owner': self.user.username,
            'likes': len(self.likes()),
            'dislikes': len(self.dislikes()),
            'comments': len(self.comment_set.all()),
        }
    
    def __str__(self):
        return f'{self.pk}\t\t- \t\t{self.body}\t\t-\t\t{'Public' if self.public else 'Private'}'

    def __repr__(self):
        return f'<user: {self.user.pk}> <post: {self.body}>'
        
class Comment(models.Model):
    body = models.CharField(max_length=850, null= True)
    timestamp = models.DateTimeField(default=timezone.localtime())
    post = models.ForeignKey(
        Post, 
        on_delete=models.CASCADE,
        null=True
    )
    author = models.ForeignKey(
        CustomUser, 
        on_delete=models.CASCADE
    )
    public = models.BooleanField(default=True)

    @staticmethod
    def create_new_comment(body, post, author):
        '''First check any comment on that post user
        already created in past then that record will send
        other wise a new record will create'''
        comment = Comment.objects.filter(post=post, author = author)
        if len(comment) == 0:
            return Comment.objects.create(body = body, post = post, author = author)
        comment = comment[0]
        comment.body = body
        return comment



    def __str__(self):
        return f'{self.author.username}\t\t - \t\t {self.body} \t\t - \t\t {self.post.pk}'

    def __repr__(self):
        return f'<user: {self.author.username}> <comment: {self.body}>'


class PostInfo(models.Model):
    '''This one will record number of like, comment and dislike number'''
    like = models.BooleanField(default=False)
    dislike = models.BooleanField(default=False)
    comment = models.OneToOneField(
        Comment,
        on_delete=models.CASCADE,
        null=True       #not all user who like will be comment
    )
    post = models.ForeignKey(
        Post,
        on_delete=models.CASCADE
    )
    user = models.ForeignKey(
        CustomUser,
        on_delete=models.CASCADE,
        null=True   #remove that annoying bitch when database reset
    )

    def save(self, *args, **kwargs):
        '''It will resolve a user can like or dislike'''
        if self.like and self.dislike:
            raise ValueError('like and dislike not allow. ')
        super().save(*args, **kwargs)

    @staticmethod
    def add_like_dislike(posts:list, user=None):
        '''This will add a like and dislike to each post '''
        for p in posts:
            if user is None:    #None for anonymous user
                p.like = False
                p.dislike = False
            else:
                if p.like_by(user):
                    p.like = True
                else:
                    p.like = False
            #There will be some user who didn't reponse on post
                if p.dislike_by(user):
                    p.dislike = True
                else:
                    p.dislike = False
        return posts
                

    def __str__(self):
        return f'<Post: {self.post.id}><like: {self.like}><dislike: {self.dislike}>'

    def __repr__(self):
        return f'<Post: {self.post.id}><like: {self.like}><dislike: {self.dislike}>'
    

class Follow(models.Model):
    '''This record all followers for a'''
    follower = models.ForeignKey(
        CustomUser,
        on_delete=models.CASCADE,
        related_name='follower'
    )
    followed = models.ForeignKey(
        CustomUser,
        on_delete=models.CASCADE,
        related_name='followed',
    )
    timestamp = models.DateField(default=timezone.localtime())

    def __str__(self):
        return f'<follower: {self.follower_id}> < followed: {self.followed_id}>'        
    
    def __repr__(self):
        return f'<follower: {self.follower_id}> < followed: {self.followed_id}>'
