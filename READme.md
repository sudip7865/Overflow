# Queue Overflow
*Queue overflow* is a clone of stack overflow using [Djanog](https://www.djangoproject.com/) in backend and 
in fronted used [HTML](https://en.wikipedia.org/wiki/HTML), [CSS](https://en.wikipedia.org/wiki/CSS) and [JavaScript](https://developer.mozilla.org/en-US/docs/Web/JavaScript).

## Roles
There was three tyes of role for user:
* Admin(Speruser)
* Moderator(Who can edit post's visiblity)
* User(Basic user who can post. )

## Features
There was few basic features:
* User Authentication.
* Post Creation.
* And some other features like follow, unfollow etc.

# Run
To run project in your machine you should install all modules those are listed in `requirments.txt` file using following command:
```
$ pip install -r requirments.txt
```
And next create a ` .env ` file in same which will hold those variable with it's value:

```
email= ADMIN_EMAIL
password = ADMIN_PASSWORD
port = EMAIL_PORT
SECRET_KEY = SECRET_KEY
POST_PER_PAGE = NUMBER_OF_POST_SHOW_EACH_PAGE
LOG_FILE_NAME = NAME_OF_LOG_FILE
ADMIN_LIST_PER_PAGE= NUMBER_OF_POST_SHOW_EACH_ADMIN_PAGE
POST_PER_API = NUMBER_OF_POST_SHOW_IN_API_REQUEST
FOLLOWERS_PER_API = NUMBER_OF_FOLLOWER_SHOW_EACH_PAGE

```

After that you can be run application locally on your machine.
