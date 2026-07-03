from sqlalchemy.orm import Session

from app.models.models import (
    AdminUser,
    Doc,
    HomepageSetting,
    IntegrationSetting,
    News,
    Player,
    Resource,
    Role,
    Server,
    SiteSetting,
)
from .security import hash_password
from app.utils.utils import now_text


def seed_db(db: Session):
    if db.query(Role).count():
        return

    roles = [
        Role(code="super_admin", name="Super Admin", permissions=["*"], description="All permissions."),
        Role(
            code="content_admin",
            name="Content Admin",
            permissions=[
                "dashboard:read",
                "news:*",
                "docs:*",
                "resources:*",
                "servers:*",
                "players:*",
                "settings:read",
                "logs:read",
            ],
            description="Content, docs, resources, servers, players and read-only settings/logs.",
        ),
        Role(code="observer", name="Observer", permissions=["dashboard:read", "players:read", "logs:read"], description="Read-only observer."),
    ]
    db.add_all(roles)
    db.add_all(
        [
            AdminUser(name="Super Admin", email="super@zzumc.com", passwordHash=hash_password("admin123"), roleCode="super_admin", status="enabled", createdAt=now_text()),
            AdminUser(name="Content Admin", email="content@zzumc.com", passwordHash=hash_password("content123"), roleCode="content_admin", status="enabled", createdAt=now_text()),
            AdminUser(name="Observer", email="observer@zzumc.com", passwordHash=hash_password("observer123"), roleCode="observer", status="enabled", createdAt=now_text()),
        ]
    )
    db.add_all(
        [
            News(title="Spring Event Preview", category="event", tags=["event"], author="ops", status="published", featured=True, pinned=True, publishedAt=now_text(), updatedAt=now_text(), slug="spring-event-2026", summary="Spring event signup opens soon.", content="## Event\n\nWelcome."),
            News(title="Admin Phase A Done", category="devlog", tags=["site"], author="dev", status="draft", updatedAt=now_text(), slug="admin-phase-a", summary="Admin shell is ready.", content="## Progress"),
            Doc(title="Join Server", group="Getting Started", order=1, status="published", author="docs", updatedAt=now_text(), slug="join-server", description="How to join.", content="# Join Server"),
            Doc(title="Common Problems", group="FAQ", order=2, status="draft", author="docs", updatedAt=now_text(), slug="common-problems", description="Troubleshooting.", content="# FAQ"),
            Resource(title="Client Pack v1.0", type="modpack", summary="Recommended client pack.", url="https://pan.example.com/client-pack", provider="cloud", status="enabled", order=1, updatedAt=now_text()),
            Resource(title="Install Guide", type="doc", summary="Install steps.", url="/docs/install-client", provider="site", status="enabled", order=2, updatedAt=now_text()),
            Server(name="Main Survival", host="mc-main.zzumc.com", port=25565, version="1.20.1", maxPlayers=150, currentPlayers=36, status="online", syncMode="status-api", weight=1, featured=True, motd="Main world", updatedAt=now_text()),
            Server(name="Event Server", host="mc-event.zzumc.com", port=25566, version="1.20.1", maxPlayers=80, currentPlayers=12, status="online", syncMode="plugin", weight=2, featured=False, motd="Weekly events", updatedAt=now_text()),
            Player(uuid="e8b2b0f7-8b6a-4fd5-9b2b-93b70ab1f0aa", username="Vigorous", nickname="Vigorous", skinSiteId="skin_1001", group="Core", canShowOnAbout=True, isAdminCandidate=True, status="active", lastSeenAt=now_text(), updatedAt=now_text()),
            Player(uuid="b9a19ffd-aa7f-4d64-9e78-70a4f8cb4151", username="ArcLight", nickname="ArcLight", skinSiteId="skin_1002", group="Builder", canShowOnAbout=True, isAdminCandidate=False, status="active", lastSeenAt=now_text(), updatedAt=now_text()),
            SiteSetting(id=1, siteName="ZZUMC", siteSubtitle="Official Site", contactEmail="admin@zzumc.com", maintenanceMode=False, aboutAutoSync=True, updatedAt=now_text()),
            HomepageSetting(id=1, heroTitle="Build Our Pixel World", heroSubtitle="Welcome to ZZUMC", announcementText="Community event every Friday 20:00.", featuredNewsCount=3, featuredServerCount=2, updatedAt=now_text()),
            IntegrationSetting(id=1, skinSiteApiBase="https://skin.example.com/api", serverStatusApiBase="https://status.example.com/mc", playerSyncCron="0 */6 * * *", requestTimeoutMs=5000, updatedAt=now_text()),
        ]
    )
    db.commit()
