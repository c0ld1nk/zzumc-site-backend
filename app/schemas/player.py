from .common import ORMModel


class PlayerOut(ORMModel):
    id: int
    uuid: str
    username: str
    nickname: str
    skinSiteId: str
    group: str
    canShowOnAbout: bool
    isAdminCandidate: bool
    status: str
    lastSeenAt: str
    updatedAt: str