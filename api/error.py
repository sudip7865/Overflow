from django.http import JsonResponse

def bad_request(message):
    '''API error for 400 or bad request'''
    response = JsonResponse({
        'error': 'Bad Request',
        'msg': message
    })
    response.status_code = 400
    return response

def unauthorized(message):
    '''API error for 401 or unauthorize user'''
    response = JsonResponse({
        'error': 'Unauthorized',
        'msg': message
    })
    response.status_code = 401
    return response

def not_found(message):
    '''error for 404 or not found'''
    response = JsonResponse({
        'error': 'Not Found',
        'msg': message
    })
    response.status_code = 404
    return response