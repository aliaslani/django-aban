from django.contrib.sites.models import Site
from django.test import TestCase
from django.urls import reverse

from apps.blog.models import Post


class PostListTests(TestCase):
    def test_posts_are_scoped_to_the_current_site(self):
        site = Site.objects.create(domain="localhost", name="Local site")
        other_site = Site.objects.create(domain="other.example", name="Other site")
        for title, slug, post_site, published in [
            ("Local post", "local", site, True),
            ("Draft post", "draft", site, False),
            ("Other post", "other", other_site, True),
        ]:
            post = Post.objects.create(title=title, slug=slug, is_published=published)
            post.sites.add(post_site)

        url = reverse("post_list")
        response = self.client.get(url, HTTP_HOST="localhost:8000")
        self.assertContains(response, "Local post")
        self.assertNotContains(response, "Draft post")
        self.assertNotContains(response, "Other post")

        response = self.client.get(url)
        self.assertEqual(response.status_code, 200)
        self.assertQuerySetEqual(response.context["posts"], [])

    def test_storefront_loads_without_a_matching_site(self):
        self.assertEqual(self.client.get(reverse("product-list")).status_code, 200)
