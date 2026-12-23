# core/admin.py
from django.contrib import admin
from django.utils import timezone

from .models import Post, Project, Tag


@admin.register(Project)
class ProjectAdmin(admin.ModelAdmin):
    """
    Admin configuration optimized for:
    - Writing narrative project case studies
    - Quickly managing visibility and priority
    - Scanning project health at a glance
    """

    # --- List view ---
    list_display = (
        "title",
        "is_public",
        "is_featured",
        "priority",
        "created_at",
        "updated_at",
    )
    list_filter = (
        "is_public",
        "is_featured",
    )
    search_fields = (
        "title",
        "short_description",
        "overview",
        "motivation",
        "how_its_built",
        "challenges",
        "lessons_learned",
    )
    ordering = ("priority", "-created_at")
    list_editable = (
        "is_public",
        "is_featured",
        "priority",
    )

    # --- Detail view ---
    prepopulated_fields = {"slug": ("title",)}

    fieldsets = (
        (
            "Core Information",
            {
                "fields": (
                    "title",
                    "slug",
                    "short_description",
                    "image_url",
                    "image_alt",
                )
            },
        ),
        (
            "Project Narrative",
            {
                "description": (
                    "Tell the story of the project."
                    "Focus on motivation, tradeoffs, and lessons learned."
                ),
                "fields": (
                    "overview",
                    "motivation",
                    "expected_outcome",
                    "how_its_built",
                    "challenges",
                    "lessons_learned",
                ),
            },
        ),
        (
            None,
            {
                "fields": (
                    "overview_html",
                    "motivation_html",
                    "expected_outcome_html",
                    "how_its_built_html",
                    "challenges_html",
                    "lessons_learned_html",
                ),
            },
        ),
        (
            "Technical Details",
            {
                "fields": (
                    "tech_stack",
                    "repo_url",
                    "live_url",
                    "blog_post_slug",
                )
            },
        ),
        (
            "Visibility & Ordering",
            {
                "fields": (
                    "is_public",
                    "is_featured",
                    "priority",
                    "status",
                )
            },
        ),
        (
            "Timestamps",
            {
                "fields": (
                    "created_at",
                    "updated_at",
                ),
                "classes": ("collapse",),
            },
        ),
    )

    readonly_fields = (
        "created_at",
        "updated_at",
        "overview_html",
        "motivation_html",
        "expected_outcome_html",
        "how_its_built_html",
        "challenges_html",
        "lessons_learned_html",
    )


@admin.register(Tag)
class TagAdmin(admin.ModelAdmin):
    list_display = ("name", "slug")
    search_fields = ("name",)
    prepopulated_fields = {"slug": ("name",)}


@admin.register(Post)
class PostAdmin(admin.ModelAdmin):
    list_display = (
        "title",
        "status",
        "published_at",
        "created_at",
    )

    list_filter = (
        "published_at",
        "tags",
    )

    search_fields = (
        "title",
        "summary",
        "content",
    )

    prepopulated_fields = {"slug": ("title",)}

    date_hierarchy = "published_at"
    ordering = ("-published_at", "-created_at")

    filter_horizontal = ("tags",)

    readonly_fields = (
        "created_at",
        "updated_at",
        "content_html",
    )

    actions = (
        "publish_selected",
        "unpublish_selected",
    )

    fieldsets = (
        (None, {
            "fields": (
                "title",
                "slug",
                "summary",
                "tags",
                "image_url",
                "image_alt",
            )
        }),
        ("Content", {
            "fields": (
                "content",
                "content_html",
            )
        }),
        ("Publishing", {
            "fields": (
                "published_at",
            )
        }),
        ("Metadata", {
            "fields": (
                "created_at",
                "updated_at",
            )
        }),
    )

    @admin.display(description="Status")
    def status(self, obj):
        if obj.published_at is None:
            return "Draft"
        return "Scheduled" if obj.published_at > timezone.now() else "Published"

    @admin.action(description="Publish selected posts")
    def publish_selected(self, request, queryset):
        for post in queryset:
            post.publish()

    @admin.action(description="Unpublish selected posts")
    def unpublish_selected(self, request, queryset):
        for post in queryset:
            post.unpublish()
