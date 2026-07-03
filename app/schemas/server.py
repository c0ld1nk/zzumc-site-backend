from .common import ORMModel


class ServerOut(ORMModel):
    id: int
    name: str
    host: str
    port: int
    version: str
    maxPlayers: int
    currentPlayers: int
    status: str
    syncMode: str
    weight: int
    featured: bool
    motd: str
    updatedAt: str