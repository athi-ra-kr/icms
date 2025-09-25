from django.db import models
import os
from urllib.parse import urlparse, parse_qs
class Institution(models.Model):
    name = models.CharField(max_length=255)
    email = models.EmailField(unique=True)
    password = models.CharField(max_length=255)
    student_limit = models.IntegerField()
    validity = models.DateField()

    def __str__(self):
        return self.name

class Student(models.Model):
    institution = models.ForeignKey(Institution, on_delete=models.CASCADE, related_name='students')
    name = models.CharField(max_length=255)
    email = models.EmailField(unique=True)
    student_id = models.CharField(max_length=100, unique=True)
    password = models.CharField(max_length=255)

    def __str__(self):
        return f"{self.name} ({self.student_id})"

class CourseTopic(models.Model):
    title = models.CharField(max_length=255)
    topic_type = models.CharField(max_length=20, choices=[("Reading", "Reading"), ("Video", "Video"), ("Task", "Task")])
    order = models.PositiveIntegerField()

    def __str__(self):
        return self.title

class CourseContent(models.Model):
    topic = models.ForeignKey('CourseTopic', on_delete=models.CASCADE)
    heading = models.CharField(max_length=255)
    pdf_file = models.FileField(upload_to='course_pdfs/', blank=True, null=True)
    video_url = models.URLField(blank=True, null=True)
    task_info = models.TextField(blank=True, null=True)

    def __str__(self):
        return f"{self.topic.title} - Content"

    def pdf_filename(self):
        return os.path.basename(self.pdf_file.name)

    def get_embed_url(self):
        """
        Converts standard YouTube URLs to embed format.
        """
        if self.video_url:
            parsed_url = urlparse(self.video_url)
            if 'youtube' in parsed_url.netloc:
                query = parse_qs(parsed_url.query)
                video_id = query.get('v')
                if video_id:
                    return f"https://www.youtube.com/embed/{video_id[0]}"
            elif 'youtu.be' in parsed_url.netloc:
                video_id = parsed_url.path.lstrip('/')
                return f"https://www.youtube.com/embed/{video_id}"
        return self.video_url

class TaskProgress(models.Model):
    student = models.ForeignKey(Student, on_delete=models.CASCADE)
    topic = models.ForeignKey(CourseTopic, on_delete=models.CASCADE)
    completed = models.BooleanField(default=False)

    class Meta:
        unique_together = ('student', 'topic')

    def __str__(self):
        return f"{self.student.name} - {self.topic.title} - {'Done' if self.completed else 'Not Done'}"




class CourseTopic1(models.Model):
    title = models.CharField(max_length=255)
    topic_type = models.CharField(
        max_length=20,
        choices=[("Reading", "Reading"), ("Video", "Video"), ("Task", "Task")]
    )
    order = models.PositiveIntegerField()

    def __str__(self):
        return self.title


class CourseContent1(models.Model):
    topic = models.ForeignKey('CourseTopic1', on_delete=models.CASCADE)
    heading = models.CharField(max_length=255)
    pdf_file = models.FileField(upload_to='course_pdfs/', blank=True, null=True)
    video_url = models.URLField(blank=True, null=True)
    task_info = models.TextField(blank=True, null=True)

    def __str__(self):
        return f"{self.topic.title} - Content"

    def pdf_filename(self):
        return os.path.basename(self.pdf_file.name)

    def get_embed_url(self):
        """
        Converts a YouTube URL into its embeddable form.
        Handles:
        - https://www.youtube.com/watch?v=VIDEO_ID
        - https://youtu.be/VIDEO_ID
        - Returns original URL if not a YouTube video.
        """
        if not self.video_url:
            return ""

        parsed_url = urlparse(self.video_url)

        if 'youtube.com' in parsed_url.netloc:
            query = parse_qs(parsed_url.query)
            video_id = query.get('v')
            if video_id:
                return f"https://www.youtube.com/embed/{video_id[0]}"

        elif 'youtu.be' in parsed_url.netloc:
            video_id = parsed_url.path.lstrip('/')
            return f"https://www.youtube.com/embed/{video_id}"

        return self.video_url  # fallback for non-YouTube URLs


class CourseTopic2(models.Model):
    title = models.CharField(max_length=255)
    topic_type = models.CharField(
        max_length=20,
        choices=[("Reading", "Reading"), ("Video", "Video"), ("Task", "Task")]
    )
    order = models.PositiveIntegerField()

    def __str__(self):
        return self.title


class CourseContent2(models.Model):
    topic = models.ForeignKey('CourseTopic2', on_delete=models.CASCADE)
    heading = models.CharField(max_length=255)
    pdf_file = models.FileField(upload_to='course_pdfs/', blank=True, null=True)
    video_url = models.URLField(blank=True, null=True)
    task_info = models.TextField(blank=True, null=True)

    def __str__(self):
        return f"{self.topic.title} - Content"

    def pdf_filename(self):
        return os.path.basename(self.pdf_file.name)

    def get_embed_url(self):
        """
        Converts a YouTube URL into its embeddable form.
        Handles:
        - https://www.youtube.com/watch?v=VIDEO_ID
        - https://youtu.be/VIDEO_ID
        - Returns original URL if not a YouTube video.
        """
        if not self.video_url:
            return ""

        parsed_url = urlparse(self.video_url)

        if 'youtube.com' in parsed_url.netloc:
            query = parse_qs(parsed_url.query)
            video_id = query.get('v')
            if video_id:
                return f"https://www.youtube.com/embed/{video_id[0]}"

        elif 'youtu.be' in parsed_url.netloc:
            video_id = parsed_url.path.lstrip('/')
            return f"https://www.youtube.com/embed/{video_id}"

        return self.video_url  # fallback for non-YouTube URLs


