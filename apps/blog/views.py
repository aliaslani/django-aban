from django.shortcuts import render
from apps.blog.models import Post


def post_list(request):
    posts = Post.objects.filter(sites=request.site, is_published=True)
    return render(request, 'blog/post_list.html', {
        'posts':posts,
        'site':request.site,
    })
