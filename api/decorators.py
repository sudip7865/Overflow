import json
from functools import wraps

from overflow.models import Info
from .error import unauthorized
from overflow import logger

def verify_pass_key(func):
    @wraps(func)
    def wrapper_verify_pass_key(*args, **kwargs):
        request = args[0]
        if json.loads(request.body)!= '':
            data = json.loads(request.body)
            try:
                if Info.verify_pass_key(data['pass_key']):      #pass_key was valid
                    return func(*args, **kwargs)
            except KeyError as e:
                print('Here got keyError', e)
                logger.info('Body ', data)
                pass
        return unauthorized('Pass key is not valid.')
    return wrapper_verify_pass_key