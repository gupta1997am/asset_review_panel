import os
import csv
import json
import uuid

from django.conf import settings
from django.shortcuts import render, redirect
from django.http import JsonResponse
from django.views.decorators.http import require_POST
from django.utils.text import get_valid_filename

from .forms import CSVUploadForm

TEMP_DIR = os.path.join(settings.MEDIA_ROOT, 'temp')

# Home Page
def home(request):
    return render(request, 'home.html')

def upload_view(request):
    if request.method == 'POST':
        form = CSVUploadForm(
                    request.POST,
                    request.FILES
               )
        if form.is_valid():
            file = form.cleaned_data['csv_file']
            media_folder = os.path.join(
                                settings.MEDIA_ROOT,
                                'asset_manifests'
                            )
            os.makedirs(
                    media_folder,
                    exist_ok=True
            )
            filename = get_valid_filename(file.name)

            save_path = os.path.join(
                            media_folder,
                            filename
                        )
            with open(save_path,'wb') as destination:
                for chunk in file.chunks():
                    destination.write(chunk)

            file.seek(0)

            try:
                decoded = file.read().decode('utf-8').splitlines()
            except UnicodeDecodeError:
                form.add_error('csv_file', 'Invalid encoding')            
                return render(request, 'asset_review_app/upload.html', {'form':form})
            reader = csv.DictReader(decoded)

            required = [
                'asset_code',
                'day_no',
                'asset_type',
                'filename'
            ]
            preview_data=[]

            for row in reader:
                missing=[]
                for field in required:
                    if not row.get(field,'').strip():
                        missing.append(field)
                row['errors']=missing
                preview_data.append(row)

            os.makedirs(
                    TEMP_DIR,
                    exist_ok=True
            )
            temp_filename = f"{uuid.uuid4()}.json"
            temp_path = os.path.join(
                            TEMP_DIR,
                            temp_filename
                        )
            with open(
                    temp_path,
                    'w',
                    encoding='utf-8'
            ) as fp:
                json.dump(
                    preview_data,
                    fp
                )

            response = redirect('review')
            response.set_cookie(
                    'preview_file',
                    temp_filename
            )
            return response
    else:
        form = CSVUploadForm()
    return render(request,'asset_review_app/upload.html',{'form':form})


def review_view(request):
    """
    Read preview JSON
    Read filter cookie
    Render preview page
    """

    rows = []
    preview_file = request.COOKIES.get('preview_file')

    if preview_file:
        path = os.path.join(TEMP_DIR, preview_file)

        if os.path.exists(path):
            with open(path, encoding='utf-8') as fp:
                rows = json.load(fp)

    filter_type = request.COOKIES.get('asset_filter', 'all')
    context = {'rows': rows, 'filter_type': filter_type}
    response = render(request, 'asset_review_app/review.html', context)

    selected = request.GET.get('filter')
    if selected:
        response.set_cookie('asset_filter', selected)
    return response


@require_POST
def validate_row(request):
    """
    AJAX endpoint
    Returns JSON
    """

    try:
        row = json.loads(request.body)

    except Exception:
        return JsonResponse(
            {
                'valid': False,
                'errors': ['Malformed JSON']
            }
        )

    errors = []
    required = ['asset_code', 'day_no', 'asset_type', 'filename']

    for field in required:
        if not row.get(field):
            errors.append(field)

    return JsonResponse(
        {
            'valid': len(errors) == 0,
            'errors': errors
        }
    )