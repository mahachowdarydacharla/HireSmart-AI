from django.conf import settings
from django.db import models

class Analysis(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="analyses")
    job_title = models.CharField(max_length=100)
    score = models.PositiveSmallIntegerField()
    similarity = models.PositiveSmallIntegerField()
    coverage = models.PositiveSmallIntegerField(null=True, blank=True)
    resume_skills = models.JSONField(default=list)
    matched = models.JSONField(default=list)
    missing = models.JSONField(default=list)
    roles = models.JSONField(default=list)
    suggestions = models.JSONField(default=list)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at", "-pk"]

    def __str__(self):
        return f"{self.job_title} — {self.score}%"
