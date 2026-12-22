import io
from django.contrib.auth import get_user_model
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase
from django.urls import reverse
from docx import Document
from reportlab.pdfgen import canvas
from .engine import compare, extract_resume, identify_skills
from .models import Analysis

JOB = "Python developer with Django, SQL, Git and Docker. Build REST API services."
RESUME = "Skills: Python, Django, SQL, Git. Projects: Created a database-backed ordering application."

def make_docx():
    buffer = io.BytesIO()
    document = Document()
    document.add_paragraph(RESUME)
    document.save(buffer)
    return SimpleUploadedFile("resume.docx", buffer.getvalue())

def make_pdf():
    buffer = io.BytesIO()
    pdf = canvas.Canvas(buffer)
    pdf.drawString(45, 760, RESUME[:75])
    pdf.drawString(45, 740, RESUME[75:])
    pdf.save()
    return SimpleUploadedFile("resume.pdf", buffer.getvalue(), content_type="application/pdf")

class EngineTests(TestCase):
    def test_skills_and_score(self):
        results = compare(RESUME, JOB)
        self.assertEqual(results["matched"], ["Django", "Git", "Python", "SQL"])
        self.assertIn("Docker", results["missing"])
        self.assertEqual(results["coverage"], 67)
        self.assertTrue(0 <= results["score"] <= 100)
        self.assertNotIn("Java", identify_skills("JavaScript"))
        self.assertIsNone(compare(RESUME, "Working with editorial manuscripts and publishing.")["coverage"])
    def test_document_extraction(self):
        self.assertIn("Python", extract_resume(make_docx()))
        self.assertIn("Python", extract_resume(make_pdf()))
    def test_invalid_file(self):
        with self.assertRaises(ValueError):
            extract_resume(SimpleUploadedFile("fake.pdf", b"not a pdf"))

class AppTests(TestCase):
    def setUp(self):
        self.user = get_user_model().objects.create_user("student", password="Testing1234!")
        self.other = get_user_model().objects.create_user("other", password="Testing1234!")
    def test_public_and_auth(self):
        self.assertEqual(self.client.get(reverse("home")).status_code, 200)
        self.assertEqual(self.client.get(reverse("dashboard")).status_code, 302)
        response = self.client.post(reverse("signup"), {"username": "fresher", "password1": "UniqueTesting1234!", "password2": "UniqueTesting1234!"})
        self.assertRedirects(response, reverse("dashboard"))
        self.assertEqual(self.client.post(reverse("logout")).status_code, 302)
    def test_upload_history_report_delete_permissions(self):
        self.client.force_login(self.user)
        response = self.client.post(reverse("analyze"), {"job_title": "Python Developer", "job_description": JOB, "resume": make_docx()})
        item = Analysis.objects.get(user=self.user)
        self.assertRedirects(response, reverse("result", args=[item.pk]))
        self.assertContains(self.client.get(reverse("result", args=[item.pk])), "Docker")
        self.assertContains(self.client.get(reverse("dashboard")), "Python Developer")
        self.assertContains(self.client.get(reverse("history")), "Python Developer")
        report = self.client.get(reverse("report", args=[item.pk]))
        self.assertEqual(report.status_code, 200)
        self.assertTrue(b"".join(report.streaming_content).startswith(b"%PDF"))
        self.assertEqual(self.client.get(reverse("delete", args=[item.pk])).status_code, 405)
        self.client.force_login(self.other)
        for route in ["result", "report"]:
            self.assertEqual(self.client.get(reverse(route, args=[item.pk])).status_code, 404)
        self.assertEqual(self.client.post(reverse("delete", args=[item.pk])).status_code, 404)
        self.client.force_login(self.user)
        self.assertRedirects(self.client.post(reverse("delete", args=[item.pk])), reverse("history"))
        self.assertFalse(Analysis.objects.exists())
    def test_pdf_upload_and_invalid_form(self):
        self.client.force_login(self.user)
        response = self.client.post(reverse("analyze"), {"job_title": "Python", "job_description": JOB, "resume": make_pdf()})
        self.assertEqual(response.status_code, 302)
        response = self.client.post(reverse("analyze"), {"job_title": "Python", "job_description": JOB, "resume": SimpleUploadedFile("wrong.pdf", b"fake")})
        self.assertContains(response, "not a valid PDF")
        self.assertEqual(Analysis.objects.count(), 1)
