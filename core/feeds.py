"""The writing feed, at /writing/feed.xml.

Atom, with each post in full so it can be read in a feed reader. Every link is
on the canonical host (core/seo.py), whichever host asked: readers use a post's
address as its identity, and a second address would show every post twice.
"""

import re

from django.contrib.syndication.views import Feed
from django.urls import reverse
from django.utils.feedgenerator import Atom1Feed

from .models import Post
from .seo import NAME, absolute


class FullTextAtomFeed(Atom1Feed):
    def add_item_elements(self, handler, item):
        super().add_item_elements(handler, item)
        handler.addQuickElement("content", item["content"], {"type": "html"})


def with_full_links(html):
    """Links and pictures on this site, given as paths, made whole: a feed
    reader has no page to resolve them against."""
    return re.sub(r'\b(href|src)="(/(?!/)[^"]*)"', lambda m: f'{m[1]}="{absolute(m[2])}"', html)


class WritingFeed(Feed):
    feed_type = FullTextAtomFeed
    title = f"{NAME}: Writing"
    subtitle = "Essays, technical notes and project write-ups on data engineering and building software."
    author_name = NAME

    def link(self):
        return absolute(reverse("core:writings_list"))

    def feed_url(self):
        return absolute(reverse("core:writing_feed"))

    def items(self):
        return Post.objects.published().prefetch_related("tags")[:20]

    def item_title(self, post):
        return post.title

    def item_description(self, post):
        return post.summary

    def item_link(self, post):
        return absolute(post.get_absolute_url())

    def item_pubdate(self, post):
        return post.published_at

    def item_updateddate(self, post):
        # A post written before it was published hasn't been updated since.
        return max(post.updated_at, post.published_at)

    def item_categories(self, post):
        return [tag.name for tag in post.tags.all()]

    def item_extra_kwargs(self, post):
        return {"content": with_full_links(post.content_html)}
