import io
from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import UserCreationForm
from django.http import FileResponse
from django.shortcuts import render, redirect, get_object_or_404
from django.views.decorators.http import require_POST
from django.db.models import Avg, Max
from django.core.paginator import Paginator
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet
from xml.sax.saxutils import escape
from .models import Analysis
from .forms import AnalyzeForm
from .engine import extract_resume, compare

def home(request):
    return render(request, "analyzer/home.html")

def signup(request):
    if request.user.is_authenticated:
        return redirect("dashboard")
    form = UserCreationForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        user = form.save()
        login(request, user)
        return redirect("dashboard")
    return render(request, "registration/signup.html", {"form": form})

@login_required
def dashboard(request):
    mine = Analysis.objects.filter(user=request.user)
    stats = mine.aggregate(average=Avg("score"), best=Max("score"))
    return render(request, "analyzer/dashboard.html", {"count": mine.count(), "stats": stats, "recent": mine[:5]})

@login_required
def analyze(request):
    form = AnalyzeForm(request.POST or None, request.FILES or None)
    if request.method == "POST" and form.is_valid():
        try:
            resume = extract_resume(form.cleaned_data["resume"])
        except ValueError as exc:
            form.add_error("resume", str(exc))
        else:
            result = compare(resume, form.cleaned_data["job_description"])
            item = Analysis.objects.create(user=request.user, job_title=form.cleaned_data["job_title"], **result)
            return redirect("result", pk=item.pk)
    return render(request, "analyzer/analyze.html", {"form": form})

@login_required
def result(request, pk):
    item = get_object_or_404(Analysis, pk=pk, user=request.user)
    return render(request, "analyzer/result.html", {"item": item})

@login_required
def history(request):
    page = Paginator(Analysis.objects.filter(user=request.user), 12).get_page(request.GET.get("page"))
    return render(request, "analyzer/history.html", {"page": page})

@login_required
@require_POST
def delete(request, pk):
    item = get_object_or_404(Analysis, pk=pk, user=request.user)
    item.delete()
    messages.success(request, "Analysis deleted.")
    return redirect("history")

@login_required
def report(request, pk):
    item = get_object_or_404(Analysis, pk=pk, user=request.user)
    buffer = io.BytesIO()
    styles = getSampleStyleSheet()
    def para(value, style="BodyText"):
        return Paragraph(escape(str(value)), styles[style])
    story = [
        para("HireSmart AI | Resume analysis", "Title"),
        para(item.job_title, "Heading2"),
        para(f"Match score: {item.score}% | Text similarity: {item.similarity}%"),
        para(f"Recognized skill coverage: {item.coverage}%" if item.coverage is not None else "Recognized skill coverage: unavailable"),
        Spacer(1, 14),
    ]
    for heading, entries in [("Matched skills", item.matched), ("Missing skills", item.missing),
                               ("Other detected resume skills", [s for s in item.resume_skills if s not in item.matched]),
                               ("Suggestions", item.suggestions),
                               ("Suggested roles", [f"{r['name']} ({r['score']}% profile overlap)" for r in item.roles])]:
        story.append(para(heading, "Heading2"))
        for entry in entries or ["None detected."]:
            story.append(para(entry))
    story.append(Spacer(1, 12))
    story.append(para("Educational estimate only. Not an employer ATS score, hiring prediction, or assessment of actual proficiency."))
    SimpleDocTemplate(buffer, title="HireSmart AI Resume Analysis").build(story)
    buffer.seek(0)
    return FileResponse(buffer, as_attachment=True, filename=f"hiresmart-report-{item.pk}.pdf", content_type="application/pdf")
