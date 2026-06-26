from django import forms
import csv

REQUIRED_HEADERS = ['asset_code','day_no','asset_type','filename']

class CSVUploadForm(forms.Form):
    csv_file = forms.FileField()

    def clean_csv_file(self):
        file = self.cleaned_data['csv_file']

        if not file.name.endswith('.csv'):
            raise forms.ValidationError("Only CSV allowed.")

        try:
            decoded = file.read().decode('utf-8').splitlines()
        except UnicodeDecodeError:
            raise forms.ValidationError(
                "CSV file must be UTF-8 encoded."
            )

        if not decoded:
            raise forms.ValidationError(
                "Empty CSV file."
            )

        file.seek(0)        

        return file