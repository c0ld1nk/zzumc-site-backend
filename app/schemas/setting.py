from .common import ORMModel


class SiteSettingOut(ORMModel):
    id: int
    siteName: str
    siteSubtitle: str
    contactEmail: str
    maintenanceMode: bool
    aboutAutoSync: bool
    updatedAt: str


class HomepageSettingOut(ORMModel):
    id: int
    heroTitle: str
    heroSubtitle: str
    announcementText: str
    featuredNewsCount: int
    featuredServerCount: int
    updatedAt: str


class IntegrationSettingOut(ORMModel):
    id: int
    skinSiteApiBase: str
    serverStatusApiBase: str
    playerSyncCron: str
    requestTimeoutMs: int
    updatedAt: str