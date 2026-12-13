from django.contrib.sites.models import Site
from django.contrib.sites.requests import RequestSite
from django.contrib.sites.shortcuts import get_current_site
from django.shortcuts import render

from apps.blog.models import Post


def post_list(request):
    try:
        site = get_current_site(request)
    except Site.DoesNotExist:
        site = RequestSite(request)
        posts = Post.objects.none()
    else:
        posts = Post.objects.filter(sites=site, is_published=True)
    return render(request, "blog/post_list.html", {"posts": posts, "site": site})
