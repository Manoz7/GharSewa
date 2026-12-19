import json
import hashlib
import time
from django.core.cache import cache
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_protect
from django.views.decorators.http import require_POST
from .services import answer

def limit(key, maximum):
    bucket = f'gharsewa:chat:{key}:{int(time.time()) // 60}'
    if cache.add(bucket, 1, timeout=70):
        return False
    try:
        return cache.incr(bucket) > maximum
    except ValueError:
        return True

@require_POST
@csrf_protect
def chat(request):
    if request.content_type != 'application/json':
        return JsonResponse({'error':'Expected JSON.'}, status=415)
    if len(request.body) > 4096:
        return JsonResponse({'error':'Request too large.'}, status=413)
    try:
        data = json.loads(request.body)
        message = data['message']
        lang = data.get('language', 'en')
        if not isinstance(message, str) or not 1 <= len(message.strip()) <= 500 or lang not in ('en','ne'):
            raise ValueError
    except (ValueError, KeyError, TypeError, AttributeError):
        return JsonResponse({'error':'Invalid message or language.'}, status=400)
    ip = hashlib.sha256(request.META.get('REMOTE_ADDR','unknown').encode()).hexdigest()
    if limit(ip, 10) or limit('global', 30):
        response = JsonResponse({'error':'Too many requests. Try again shortly.'}, status=429)
        response['Retry-After'] = '60'
        return response
    reply, source = answer(message.strip(), lang)
    return JsonResponse({'reply':reply,'source':source})
