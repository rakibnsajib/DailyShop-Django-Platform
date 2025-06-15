import hashlib

from django.core.management.base import BaseCommand
from django.db import transaction

from catalog.models import Product


CATEGORY_TEMPLATES = {
    "Studio Essentials": [
        (
            "{name} anchors your workspace with a calm, minimal profile and practical ergonomics for long sessions. "
            "Every detail is tuned for daily use, from smooth finishes to sturdy construction that resists wear. "
            "Its footprint is sized to keep your desk open while still delivering the function you need. "
            "Use it as a reliable cornerstone for a focused, clutter-free setup that stays consistent week after week."
        ),
        (
            "{name} is built to elevate studio routines with a clean silhouette and quiet performance. "
            "Thoughtful proportions keep your work surface tidy while maintaining easy access to essential features. "
            "Materials are selected for stability and long-term durability without adding unnecessary bulk. "
            "It fits naturally into modern desks, helping you keep momentum during deep work and planning."
        ),
    ],
    "Travel Ready": [
        (
            "{name} is designed for quick transitions, with lightweight construction and travel-smart utility. "
            "The layout favors fast access so your essentials are always within reach on the move. "
            "Compact proportions keep it easy to carry while still delivering dependable performance. "
            "Take it from airport lines to weekend sprints and keep your gear organized the entire way."
        ),
        (
            "{name} supports mobility without sacrificing polish, pairing durable materials with a clean, modern look. "
            "Its design prioritizes easy packing and reliable daily use in changing environments. "
            "Subtle details improve handling and storage so you can move efficiently. "
            "It is a dependable travel companion that keeps pace with busy schedules and shifting locations."
        ),
    ],
    "Smart Home": [
        (
            "{name} simplifies daily routines with connected control and a clean, understated design. "
            "Setup is straightforward so you can start using it quickly without complex configuration. "
            "The interface stays intuitive while still offering the features you expect in a modern space. "
            "It blends into your home while quietly elevating comfort, visibility, and day-to-day convenience."
        ),
        (
            "{name} brings smart functionality into your space with a minimal footprint and polished finish. "
            "It is tuned for reliability, providing consistent performance and easy access to key features. "
            "The design integrates smoothly with contemporary interiors and common routines. "
            "Use it to automate small moments and build a more responsive home environment."
        ),
    ],
    "Audio Craft": [
        (
            "{name} delivers rich, balanced audio with a focus on clarity across vocals and instrument detail. "
            "Comfort and fit are prioritized so you can listen longer without distraction. "
            "Controls stay simple while performance remains refined for daily sessions. "
            "It is an easy pick for focused work, relaxed listening, and consistent sound quality."
        ),
        (
            "{name} is engineered for clean playback with a tuned profile that keeps bass controlled and mids clear. "
            "The design reduces fatigue during long use while maintaining a sleek, modern look. "
            "Everyday durability ensures it keeps up with regular listening habits. "
            "It is a polished companion for playlists, calls, and creative sessions."
        ),
    ],
    "Wellness Tech": [
        (
            "{name} supports steady routines with gentle guidance and a design that feels calm and approachable. "
            "It provides the right nudge without overwhelming your day or demanding complex setup. "
            "Subtle feedback helps you build consistent habits and track progress over time. "
            "Use it as a quiet partner for wellness goals, daily balance, and intentional self-care."
        ),
        (
            "{name} brings mindful structure to your day with simple interactions and reliable feedback. "
            "The experience is designed to be supportive, not distracting, so you can stay focused. "
            "Durable construction and easy use make it a dependable part of your routine. "
            "It helps you stay consistent and motivated as you build healthier daily patterns."
        ),
    ],
    "Creative Kits": [
        (
            "{name} is built for creators who want a clean, dependable tool that keeps ideas moving. "
            "The design favors precision and control while staying approachable for everyday use. "
            "Materials and form are chosen to reduce friction so your workflow stays uninterrupted. "
            "Use it to sketch, prototype, and produce with steady momentum and confident results."
        ),
        (
            "{name} supports creative focus with tools that feel intuitive and reliable from the first use. "
            "The layout encourages quick setup and easy iteration across projects. "
            "Durable components keep performance consistent through repeated sessions. "
            "It is a steady partner for experimenting, refining, and shipping your best work."
        ),
    ],
}

GENERIC_TEMPLATES = [
    (
        "{name} is a dependable pick with a clean silhouette and practical performance for everyday use. "
        "Its balanced proportions and durable build make it easy to integrate into your routine. "
        "The experience stays simple while still delivering the essentials you care about most. "
        "Choose it for consistent results, polished styling, and long-term reliability."
    ),
    (
        "{name} delivers a polished experience with thoughtful details that make daily use feel effortless. "
        "Design choices focus on stability and clarity so it fits smoothly into modern setups. "
        "It is built to last, with materials selected for steady performance over time. "
        "A strong all-around option when you want function and style in equal measure."
    ),
]


def build_description(product):
    category_name = product.category.name if product.category else ""
    templates = CATEGORY_TEMPLATES.get(category_name, GENERIC_TEMPLATES)
    hash_value = int(hashlib.sha256(product.name.encode("utf-8")).hexdigest(), 16)
    template = templates[hash_value % len(templates)]
    return template.format(name=product.name, category=category_name)


class Command(BaseCommand):
    help = "Fill missing product descriptions with consistent, category-based copy."

    def add_arguments(self, parser):
        parser.add_argument(
            "--force",
            action="store_true",
            help="Overwrite existing descriptions instead of only filling blanks.",
        )

    @transaction.atomic
    def handle(self, *args, **options):
        overwrite = options["force"]
        updated = 0
        for product in Product.objects.select_related("category"):
            if not overwrite and product.description and product.description.strip():
                continue
            product.description = build_description(product)
            product.save(update_fields=["description"])
            updated += 1

        if updated:
            self.stdout.write(self.style.SUCCESS(f"Descriptions updated: {updated}"))
        else:
            self.stdout.write(self.style.WARNING("No products needed description updates."))
