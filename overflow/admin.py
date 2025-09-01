import os
from django.contrib import admin

from .models import Post, Info, Comment
# Register your models here.

class InfoAdmin(admin.ModelAdmin):
    list_filter = ('user', 'is_verified', 'role')

class PostAdmin(admin.ModelAdmin):
    list_filter = ('user', )
    list_per_page = int(os.environ.get('ADMIN_LIST_PER_PAGE', 20))

class CommentAdmin(admin.ModelAdmin):
    list_filter = ('author', 'post')
    list_per_page = int(os.environ.get('ADMIN_LIST_PER_PAGE', 20))

admin.site.register(Post, PostAdmin)
admin.site.register(Info, InfoAdmin)
admin.site.register(Comment, CommentAdmin)
