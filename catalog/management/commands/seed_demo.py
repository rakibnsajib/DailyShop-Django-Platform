from decimal import Decimal

from django.core.management.base import BaseCommand
from django.db import transaction

from catalog.models import Category, Product


class Command(BaseCommand):
    help = "Seed demo categories and products."

    def add_arguments(self, parser):
        parser.add_argument(
            "--reset",
            action="store_true",
            help="Delete existing catalog data before seeding.",
        )

    @transaction.atomic
    def handle(self, *args, **options):
        if options["reset"]:
            Product.objects.all().delete()
            Category.objects.all().delete()
            self.stdout.write(self.style.WARNING("Existing catalog data deleted."))

        categories = [
            {
                "name": "Studio Essentials",
                "description": "Minimal pieces for calm, focused workspaces.",
            },
            {
                "name": "Travel Ready",
                "description": "Lightweight picks for mobile creators.",
            },
            {
                "name": "Smart Home",
                "description": "Connected gear that fits modern routines.",
            },
            {
                "name": "Audio Craft",
                "description": "Immersive sound tools for deep focus.",
            },
            {
                "name": "Wellness Tech",
                "description": "Balance your day with mindful devices.",
            },
            {
                "name": "Creative Kits",
                "description": "Tools that spark new ideas and projects.",
            },
        ]

        category_map = {}
        for data in categories:
            category, _ = Category.objects.get_or_create(
                name=data["name"],
                defaults={"description": data["description"], "is_active": True},
            )
            category_map[data["name"]] = category

        products = [
            {
                "name": "Aurora Desk Lamp",
                "category": "Studio Essentials",
                "description": "Soft, warm illumination with dimmable control and aluminum finish.",
                "price": Decimal("89.00"),
                "sku": "ST-1001",
                "stock": 24,
                "image_url": "https://images.unsplash.com/photo-1519710164239-da123dc03ef4?auto=format&fit=crop&w=1000&q=80",
            },
            {
                "name": "Nimbus Ergonomic Chair",
                "category": "Studio Essentials",
                "description": "Balanced posture support with breathable mesh and quiet glide wheels.",
                "price": Decimal("229.00"),
                "sku": "ST-1002",
                "stock": 12,
                "image_url": "https://images.unsplash.com/photo-1501045661006-fcebe0257c3f?auto=format&fit=crop&w=1000&q=80",
            },
            {
                "name": "Arc Wireless Charger",
                "category": "Studio Essentials",
                "description": "Fast, clean charging pad with a subtle ambient glow.",
                "price": Decimal("49.00"),
                "sku": "ST-1003",
                "stock": 60,
                "image_url": "https://images.unsplash.com/photo-1517336714731-489689fd1ca8?auto=format&fit=crop&w=1000&q=80",
            },
            {
                "name": "Atlas Weekender Pack",
                "category": "Travel Ready",
                "description": "Weatherproof carry with smart compartments and hidden cable storage.",
                "price": Decimal("138.00"),
                "sku": "TR-2001",
                "stock": 33,
                "image_url": "https://images.unsplash.com/photo-1483985988355-763728e1935b?auto=format&fit=crop&w=1000&q=80",
            },
            {
                "name": "Orbit Mobile Stand",
                "category": "Travel Ready",
                "description": "Foldable stand for phones and tablets, built from anodized alloy.",
                "price": Decimal("29.00"),
                "sku": "TR-2002",
                "stock": 90,
                "image_url": "https://images.unsplash.com/photo-1511690656952-34342bb7c2f2?auto=format&fit=crop&w=1000&q=80",
            },
            {
                "name": "Pulse Noise Cancelling Buds",
                "category": "Audio Craft",
                "description": "Active noise control with a deep bass signature and long battery life.",
                "price": Decimal("149.00"),
                "sku": "AU-3001",
                "stock": 40,
                "image_url": "https://images.unsplash.com/photo-1505740420928-5e560c06d30e?auto=format&fit=crop&w=1000&q=80",
            },
            {
                "name": "Lumen Smart Speaker",
                "category": "Smart Home",
                "description": "Voice-ready speaker with room-filling sound and adaptive EQ.",
                "price": Decimal("119.00"),
                "sku": "SH-4001",
                "stock": 28,
                "image_url": "https://images.unsplash.com/photo-1546435770-a3e426bf472b?auto=format&fit=crop&w=1000&q=80",
            },
            {
                "name": "Harbor Air Purifier",
                "category": "Smart Home",
                "description": "Quiet filtration with real-time air quality feedback.",
                "price": Decimal("199.00"),
                "sku": "SH-4002",
                "stock": 18,
                "image_url": "https://images.unsplash.com/photo-1524758631624-e2822e304c36?auto=format&fit=crop&w=1000&q=80",
            },
            {
                "name": "Calm Light Therapy Panel",
                "category": "Wellness Tech",
                "description": "Soft daylight tones for focus, mood, and reset routines.",
                "price": Decimal("79.00"),
                "sku": "WT-5001",
                "stock": 45,
                "image_url": "https://images.unsplash.com/photo-1483985988355-763728e1935b?auto=format&fit=crop&w=1000&q=80",
            },
            {
                "name": "Ripple Hydration Bottle",
                "category": "Wellness Tech",
                "description": "Insulated steel bottle with hourly glow reminders.",
                "price": Decimal("39.00"),
                "sku": "WT-5002",
                "stock": 70,
                "image_url": "https://images.unsplash.com/photo-1526401485004-2fda9f5aee90?auto=format&fit=crop&w=1000&q=80",
            },
            {
                "name": "Nova Drawing Tablet",
                "category": "Creative Kits",
                "description": "Pressure-sensitive tablet with a matte surface and precision pen.",
                "price": Decimal("159.00"),
                "sku": "CK-6001",
                "stock": 22,
                "image_url": "https://images.unsplash.com/photo-1517694712202-14dd9538aa97?auto=format&fit=crop&w=1000&q=80",
            },
            {
                "name": "Drift Keyboard Studio",
                "category": "Creative Kits",
                "description": "Mechanical keyboard with warm backlight and programmable macros.",
                "price": Decimal("129.00"),
                "sku": "CK-6002",
                "stock": 36,
                "image_url": "https://images.unsplash.com/photo-1517433456452-f9633a875f6f?auto=format&fit=crop&w=1000&q=80",
            },
            {
                "name": "Solace Desk Mat",
                "category": "Studio Essentials",
                "description": "Large woven desk mat with subtle texture and spill resistance.",
                "price": Decimal("25.00"),
                "sku": "ST-1004",
                "stock": 80,
                "image_url": "https://images.unsplash.com/photo-1515879218367-8466d910aaa4?auto=format&fit=crop&w=1000&q=80",
            },
            {
                "name": "Linea Notebook Set",
                "category": "Studio Essentials",
                "description": "Minimal stationery kit for planning sprints and product launches.",
                "price": Decimal("18.00"),
                "sku": "ST-1005",
                "stock": 120,
                "image_url": "https://images.unsplash.com/photo-1516979187457-637abb4f9353?auto=format&fit=crop&w=1000&q=80",
            },
            {
                "name": "Slate Standing Desk",
                "category": "Studio Essentials",
                "description": "Electric standing desk with memory presets and quiet motor.",
                "price": Decimal("429.00"),
                "sku": "ST-1006",
                "stock": 14,
                "image_url": "https://images.unsplash.com/photo-1504384308090-c894fdcc538d?auto=format&fit=crop&w=1000&q=80",
            },
            {
                "name": "Tempo Smart Mug",
                "category": "Studio Essentials",
                "description": "Temperature controlled mug for long deep-focus sessions.",
                "price": Decimal("69.00"),
                "sku": "ST-1007",
                "stock": 35,
                "image_url": "https://images.unsplash.com/photo-1517705008128-361805f42e86?auto=format&fit=crop&w=1000&q=80",
            },
            {
                "name": "Compass Travel Organizer",
                "category": "Travel Ready",
                "description": "Structured organizer with passport, tech, and cable storage.",
                "price": Decimal("45.00"),
                "sku": "TR-2003",
                "stock": 55,
                "image_url": "https://images.unsplash.com/photo-1483985988355-763728e1935b?auto=format&fit=crop&w=1000&q=80",
            },
            {
                "name": "Glide Carry-on",
                "category": "Travel Ready",
                "description": "Lightweight spinner with integrated battery pack slot.",
                "price": Decimal("249.00"),
                "sku": "TR-2004",
                "stock": 22,
                "image_url": "https://images.unsplash.com/photo-1469854523086-cc02fe5d8800?auto=format&fit=crop&w=1000&q=80",
            },
            {
                "name": "Trail Compact Camera",
                "category": "Travel Ready",
                "description": "Mirrorless camera with crisp optics for journeys.",
                "price": Decimal("599.00"),
                "sku": "TR-2005",
                "stock": 9,
                "image_url": "https://images.unsplash.com/photo-1469474968028-56623f02e42e?auto=format&fit=crop&w=1000&q=80",
            },
            {
                "name": "Relay Power Bank",
                "category": "Travel Ready",
                "description": "Fast-charge 20k mAh power bank with smart display.",
                "price": Decimal("59.00"),
                "sku": "TR-2006",
                "stock": 68,
                "image_url": "https://images.unsplash.com/photo-1517336714731-489689fd1ca8?auto=format&fit=crop&w=1000&q=80",
            },
            {
                "name": "Nest Thermostat Pro",
                "category": "Smart Home",
                "description": "Adaptive thermostat with energy insights and scheduling.",
                "price": Decimal("199.00"),
                "sku": "SH-4003",
                "stock": 25,
                "image_url": "https://images.unsplash.com/photo-1504384308090-c894fdcc538d?auto=format&fit=crop&w=1000&q=80",
            },
            {
                "name": "Halo Smart Bulbs",
                "category": "Smart Home",
                "description": "Color-tunable LED bulbs with scene presets.",
                "price": Decimal("35.00"),
                "sku": "SH-4004",
                "stock": 100,
                "image_url": "https://images.unsplash.com/photo-1484704849700-f032a568e944?auto=format&fit=crop&w=1000&q=80",
            },
            {
                "name": "Vista Doorbell Cam",
                "category": "Smart Home",
                "description": "HD doorbell camera with motion alerts and night vision.",
                "price": Decimal("149.00"),
                "sku": "SH-4005",
                "stock": 30,
                "image_url": "https://images.unsplash.com/photo-1519710164239-da123dc03ef4?auto=format&fit=crop&w=1000&q=80",
            },
            {
                "name": "Guard Smart Lock",
                "category": "Smart Home",
                "description": "Keyless entry with mobile access and guest codes.",
                "price": Decimal("179.00"),
                "sku": "SH-4006",
                "stock": 27,
                "image_url": "https://images.unsplash.com/photo-1519710164239-da123dc03ef4?auto=format&fit=crop&w=1000&q=80",
            },
            {
                "name": "Echo Studio Headphones",
                "category": "Audio Craft",
                "description": "Studio-grade headphones with balanced monitoring sound.",
                "price": Decimal("189.00"),
                "sku": "AU-3002",
                "stock": 32,
                "image_url": "https://images.unsplash.com/photo-1511367461989-f85a21fda167?auto=format&fit=crop&w=1000&q=80",
            },
            {
                "name": "Wave Portable Speaker",
                "category": "Audio Craft",
                "description": "Compact speaker with rich bass and waterproof shell.",
                "price": Decimal("79.00"),
                "sku": "AU-3003",
                "stock": 58,
                "image_url": "https://images.unsplash.com/photo-1493238792000-8113da705763?auto=format&fit=crop&w=1000&q=80",
            },
            {
                "name": "Studio Mic Kit",
                "category": "Audio Craft",
                "description": "USB condenser microphone with pop filter and arm.",
                "price": Decimal("119.00"),
                "sku": "AU-3004",
                "stock": 26,
                "image_url": "https://images.unsplash.com/photo-1454922915609-78549ad709bb?auto=format&fit=crop&w=1000&q=80",
            },
            {
                "name": "Rhythm Record Player",
                "category": "Audio Craft",
                "description": "Modern turntable with Bluetooth out and clean lines.",
                "price": Decimal("249.00"),
                "sku": "AU-3005",
                "stock": 11,
                "image_url": "https://images.unsplash.com/photo-1514525253161-7a46d19cd819?auto=format&fit=crop&w=1000&q=80",
            },
            {
                "name": "Balance Sleep Monitor",
                "category": "Wellness Tech",
                "description": "Track sleep cycles and recovery insights nightly.",
                "price": Decimal("129.00"),
                "sku": "WT-5003",
                "stock": 34,
                "image_url": "https://images.unsplash.com/photo-1517245386807-bb43f82c33c4?auto=format&fit=crop&w=1000&q=80",
            },
            {
                "name": "Sage Aromatherapy Diffuser",
                "category": "Wellness Tech",
                "description": "Quiet ultrasonic diffuser with ambient lighting.",
                "price": Decimal("49.00"),
                "sku": "WT-5004",
                "stock": 47,
                "image_url": "https://images.unsplash.com/photo-1515378791036-0648a3ef77b2?auto=format&fit=crop&w=1000&q=80",
            },
            {
                "name": "Flow Meditation Headband",
                "category": "Wellness Tech",
                "description": "Guided breathing sessions with gentle haptic cues.",
                "price": Decimal("99.00"),
                "sku": "WT-5005",
                "stock": 21,
                "image_url": "https://images.unsplash.com/photo-1524758631624-e2822e304c36?auto=format&fit=crop&w=1000&q=80",
            },
            {
                "name": "Pulse Fitness Tracker",
                "category": "Wellness Tech",
                "description": "Daily activity tracker with hydration reminders.",
                "price": Decimal("59.00"),
                "sku": "WT-5006",
                "stock": 70,
                "image_url": "https://images.unsplash.com/photo-1517433456452-f9633a875f6f?auto=format&fit=crop&w=1000&q=80",
            },
            {
                "name": "Orbit Sketch Kit",
                "category": "Creative Kits",
                "description": "Premium sketchbook set with graphite essentials.",
                "price": Decimal("35.00"),
                "sku": "CK-6003",
                "stock": 44,
                "image_url": "https://images.unsplash.com/photo-1516979187457-637abb4f9353?auto=format&fit=crop&w=1000&q=80",
            },
            {
                "name": "Pixel Marker Set",
                "category": "Creative Kits",
                "description": "Dual-tip marker set with rich pigments.",
                "price": Decimal("55.00"),
                "sku": "CK-6004",
                "stock": 50,
                "image_url": "https://images.unsplash.com/photo-1519331379826-f10be5486c6f?auto=format&fit=crop&w=1000&q=80",
            },
            {
                "name": "Focus Color Wheel",
                "category": "Creative Kits",
                "description": "Analog color planning tool for designers.",
                "price": Decimal("19.00"),
                "sku": "CK-6005",
                "stock": 90,
                "image_url": "https://images.unsplash.com/photo-1523413651479-597eb2da0ad6?auto=format&fit=crop&w=1000&q=80",
            },
            {
                "name": "Studio Lighting Kit",
                "category": "Creative Kits",
                "description": "Softbox lighting for product shoots and portraits.",
                "price": Decimal("139.00"),
                "sku": "CK-6006",
                "stock": 16,
                "image_url": "https://images.unsplash.com/photo-1484704849700-f032a568e944?auto=format&fit=crop&w=1000&q=80",
            },
            {
                "name": "Zen Desk Plant",
                "category": "Studio Essentials",
                "description": "Low-maintenance greenery for calm desks.",
                "price": Decimal("22.00"),
                "sku": "ST-1008",
                "stock": 60,
                "image_url": "https://images.unsplash.com/photo-1441974231531-c6227db76b6e?auto=format&fit=crop&w=1000&q=80",
            },
            {
                "name": "Orbit Cable Organizer",
                "category": "Studio Essentials",
                "description": "Magnetic cable clips with a clean finish.",
                "price": Decimal("15.00"),
                "sku": "ST-1009",
                "stock": 140,
                "image_url": "https://images.unsplash.com/photo-1484704849700-f032a568e944?auto=format&fit=crop&w=1000&q=80",
            },
            {
                "name": "Summit Travel Adapter",
                "category": "Travel Ready",
                "description": "Universal adapter with dual USB-C ports.",
                "price": Decimal("32.00"),
                "sku": "TR-2007",
                "stock": 75,
                "image_url": "https://images.unsplash.com/photo-1512436991641-6745cdb1723f?auto=format&fit=crop&w=1000&q=80",
            },
            {
                "name": "Beacon Luggage Tag",
                "category": "Travel Ready",
                "description": "Aluminum tag with discreet ID pocket.",
                "price": Decimal("12.00"),
                "sku": "TR-2008",
                "stock": 150,
                "image_url": "https://images.unsplash.com/photo-1500530855697-b586d89ba3ee?auto=format&fit=crop&w=1000&q=80",
            },
            {
                "name": "Pulse Compact Tripod",
                "category": "Travel Ready",
                "description": "Foldable tripod with adjustable phone mount.",
                "price": Decimal("29.00"),
                "sku": "TR-2009",
                "stock": 65,
                "image_url": "https://images.unsplash.com/photo-1500530855697-b586d89ba3ee?auto=format&fit=crop&w=1000&q=80",
            },
            {
                "name": "Arc Smart Scale",
                "category": "Wellness Tech",
                "description": "Body composition scale with multi-user sync.",
                "price": Decimal("69.00"),
                "sku": "WT-5007",
                "stock": 28,
                "image_url": "https://images.unsplash.com/photo-1517245386807-bb43f82c33c4?auto=format&fit=crop&w=1000&q=80",
            },
            {
                "name": "Lumen Mood Journal",
                "category": "Wellness Tech",
                "description": "Guided daily journal with mindful prompts.",
                "price": Decimal("24.00"),
                "sku": "WT-5008",
                "stock": 80,
                "image_url": "https://images.unsplash.com/photo-1516979187457-637abb4f9353?auto=format&fit=crop&w=1000&q=80",
            },
            {
                "name": "Orbit Desk Shelf",
                "category": "Studio Essentials",
                "description": "Compact shelf to raise monitors and store gear.",
                "price": Decimal("79.00"),
                "sku": "ST-1010",
                "stock": 26,
                "image_url": "https://images.unsplash.com/photo-1504384308090-c894fdcc538d?auto=format&fit=crop&w=1000&q=80",
            },
            {
                "name": "Delta Smart Plug",
                "category": "Smart Home",
                "description": "Voice-ready smart plug with schedule controls.",
                "price": Decimal("29.00"),
                "sku": "SH-4007",
                "stock": 92,
                "image_url": "https://images.unsplash.com/photo-1504384308090-c894fdcc538d?auto=format&fit=crop&w=1000&q=80",
            },
            {
                "name": "Vista Air Quality Sensor",
                "category": "Smart Home",
                "description": "Monitors indoor air quality with app alerts.",
                "price": Decimal("89.00"),
                "sku": "SH-4008",
                "stock": 30,
                "image_url": "https://images.unsplash.com/photo-1524758631624-e2822e304c36?auto=format&fit=crop&w=1000&q=80",
            },
            {
                "name": "Pulse Smart Curtains",
                "category": "Smart Home",
                "description": "Automated curtain system with sunrise routines.",
                "price": Decimal("219.00"),
                "sku": "SH-4009",
                "stock": 12,
                "image_url": "https://images.unsplash.com/photo-1484704849700-f032a568e944?auto=format&fit=crop&w=1000&q=80",
            },
            {
                "name": "Forge Docking Station",
                "category": "Studio Essentials",
                "description": "Dock with dual 4K display support and fast IO.",
                "price": Decimal("189.00"),
                "sku": "ST-1011",
                "stock": 18,
                "image_url": "https://images.unsplash.com/photo-1517336714731-489689fd1ca8?auto=format&fit=crop&w=1000&q=80",
            },
            {
                "name": "Drift Noise Machine",
                "category": "Wellness Tech",
                "description": "White noise machine with custom soundscapes.",
                "price": Decimal("49.00"),
                "sku": "WT-5009",
                "stock": 40,
                "image_url": "https://images.unsplash.com/photo-1484704849700-f032a568e944?auto=format&fit=crop&w=1000&q=80",
            },
            {
                "name": "Signal Streaming Light",
                "category": "Creative Kits",
                "description": "Ring light with adjustable warmth and brightness.",
                "price": Decimal("89.00"),
                "sku": "CK-6007",
                "stock": 20,
                "image_url": "https://images.unsplash.com/photo-1484704849700-f032a568e944?auto=format&fit=crop&w=1000&q=80",
            },
            {
                "name": "Vector Portable SSD",
                "category": "Creative Kits",
                "description": "Fast external SSD for project backups.",
                "price": Decimal("149.00"),
                "sku": "CK-6008",
                "stock": 22,
                "image_url": "https://images.unsplash.com/photo-1517336714731-489689fd1ca8?auto=format&fit=crop&w=1000&q=80",
            },
        ]



        created_count = 0
        for item in products:
            category = category_map[item["category"]]
            product, created = Product.objects.get_or_create(
                sku=item["sku"],
                defaults={
                    "category": category,
                    "name": item["name"],
                    "description": item["description"],
                    "price": item["price"],
                    "stock": item["stock"],
                    "image_url": item["image_url"],
                    "is_active": True,
                },
            )
            if created:
                created_count += 1
            else:
                product.category = category
                product.name = item["name"]
                product.description = item["description"]
                product.price = item["price"]
                product.stock = item["stock"]
                product.image_url = item["image_url"]
                product.is_active = True
                product.save()

        self.stdout.write(self.style.SUCCESS(f"Seed complete. Products created: {created_count}"))
