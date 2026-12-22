from django import forms
from .engine import MAX_BYTES

class AnalyzeForm(forms.Form):
    job_title = forms.CharField(max_length=100, widget=forms.TextInput(attrs={"placeholder": "e.g. Python Developer"}))
    resume = forms.FileField(widget=forms.ClearableFileInput(attrs={"accept": ".pdf,.docx"}))
    job_description = forms.CharField(min_length=30, max_length=20000, widget=forms.Textarea(attrs={"rows": 8, "placeholder": "Paste job responsibilities and required skills here..."}))

    def clean_resume(self):
        file = self.cleaned_data["resume"]
        if not file.name.lower().endswith((".pdf", ".docx")):
            raise forms.ValidationError("Only PDF and DOCX are supported.")
        if file.size > MAX_BYTES:
            raise forms.ValidationError("Maximum file size is 5 MB.")
        return file
