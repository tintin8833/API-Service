def session_username(request):
    if request.user.is_authenticated:
        return {'session_username': request.user.username}
    return {'session_username': None}
