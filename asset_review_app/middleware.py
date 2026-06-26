from django.conf import settings
from django.http import HttpResponse


class UploadSizeMiddleware:

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        if request.path.startswith('/upload/'):

            max_size = getattr(settings, 'MAX_UPLOAD_SIZE', 2 * 1024 * 1024)
            length = request.META.get('CONTENT_LENGTH')

            try:
                length = int(length)
            except (TypeError, ValueError):
                length = 0

            if length > max_size:
                return HttpResponse("Uploaded file exceeds 2 MB limit.", status=413)
            
        response = self.get_response(request)
        return response