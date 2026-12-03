from django.db import models
from django.contrib.sites.models import Site
from apps.core.models import TimeStampedModel

class Post(TimeStampedModel):
    title = models.CharField(max_length=200)
    slug = models.SlugField(unique=True)
    content = models.TextField()
    sites = models.ManyToManyField(Site)
    is_published = models.BooleanField(default=False)
    def __str__(self):
        return self.title
