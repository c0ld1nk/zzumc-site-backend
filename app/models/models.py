from sqlalchemy import Boolean, Column, ForeignKey, Integer, JSON, String, Text
from sqlalchemy.orm import relationship

from app.database import Base


class Role(Base):
    __tablename__ = "roles"

    id = Column(Integer, primary_key=True)
    code = Column(String(80), unique=True, nullable=False)
    name = Column(String(120), nullable=False)
    permissions = Column(JSON, nullable=False, default=list)
    description = Column(Text, default="")


class AdminUser(Base):
    __tablename__ = "admin_users"

    id = Column(Integer, primary_key=True)
    name = Column(String(120), nullable=False)
    email = Column(String(255), unique=True, nullable=False, index=True)
    passwordHash = Column(String(255), nullable=False)
    roleCode = Column(String(80), ForeignKey("roles.code"), nullable=False)
    status = Column(String(20), default="enabled")
    lastLoginAt = Column(String(20), default="")
    createdAt = Column(String(20), default="")
    role = relationship("Role")


class RefreshToken(Base):
    __tablename__ = "refresh_tokens"

    id = Column(Integer, primary_key=True)
    userId = Column(Integer, ForeignKey("admin_users.id"), nullable=False, index=True)
    tokenHash = Column(String(64), unique=True, nullable=False, index=True)
    expiresAt = Column(Integer, nullable=False)
    revoked = Column(Boolean, default=False)


class News(Base):
    __tablename__ = "news"

    id = Column(Integer, primary_key=True)
    title = Column(String(255), nullable=False)
    category = Column(String(120), default="")
    tags = Column(JSON, default=list)
    author = Column(String(120), default="")
    status = Column(String(20), default="draft")
    featured = Column(Boolean, default=False)
    pinned = Column(Boolean, default=False)
    publishedAt = Column(String(20), default="")
    updatedAt = Column(String(20), default="")
    slug = Column(String(160), unique=True, nullable=False)
    summary = Column(Text, default="")
    content = Column(Text, default="")


class Doc(Base):
    __tablename__ = "docs"

    id = Column(Integer, primary_key=True)
    title = Column(String(255), nullable=False)
    group = Column(String(120), default="")
    order = Column(Integer, default=1, index=True)
    status = Column(String(20), default="draft")
    author = Column(String(120), default="")
    updatedAt = Column(String(20), default="")
    slug = Column(String(160), unique=True, nullable=False)
    description = Column(Text, default="")
    content = Column(Text, default="")


class Resource(Base):
    __tablename__ = "resources"

    id = Column(Integer, primary_key=True)
    title = Column(String(255), nullable=False)
    type = Column(String(80), default="")
    summary = Column(Text, default="")
    url = Column(Text, default="")
    provider = Column(String(120), default="")
    status = Column(String(20), default="enabled")
    order = Column(Integer, default=1, index=True)
    updatedAt = Column(String(20), default="")


class Server(Base):
    __tablename__ = "servers"

    id = Column(Integer, primary_key=True)
    name = Column(String(160), nullable=False)
    host = Column(String(255), nullable=False)
    port = Column(Integer, default=25565)
    version = Column(String(80), default="")
    maxPlayers = Column(Integer, default=100)
    currentPlayers = Column(Integer, default=0)
    status = Column(String(20), default="offline")
    syncMode = Column(String(40), default="status-api")
    weight = Column(Integer, default=1, index=True)
    featured = Column(Boolean, default=False)
    motd = Column(Text, default="")
    updatedAt = Column(String(20), default="")


class Player(Base):
    __tablename__ = "players"

    id = Column(Integer, primary_key=True)
    uuid = Column(String(80), unique=True, nullable=False)
    username = Column(String(80), nullable=False, index=True)
    nickname = Column(String(120), default="")
    skinSiteId = Column(String(80), default="")
    group = Column(String(120), default="")
    canShowOnAbout = Column(Boolean, default=False)
    isAdminCandidate = Column(Boolean, default=False)
    status = Column(String(20), default="active")
    lastSeenAt = Column(String(20), default="")
    updatedAt = Column(String(20), default="")


class OperationLog(Base):
    __tablename__ = "operation_logs"

    id = Column(Integer, primary_key=True)
    actor = Column(String(120), default="")
    module = Column(String(80), index=True, default="")
    action = Column(String(80), default="")
    target = Column(Text, default="")
    result = Column(String(40), default="success")
    createdAt = Column(String(20), index=True, default="")


class LoginLog(Base):
    __tablename__ = "login_logs"

    id = Column(Integer, primary_key=True)
    email = Column(String(255), index=True, default="")
    status = Column(String(40), default="")
    ip = Column(String(80), default="")
    createdAt = Column(String(20), index=True, default="")
    userAgent = Column(Text, default="")


class PlayerSyncLog(Base):
    __tablename__ = "player_sync_logs"

    id = Column(Integer, primary_key=True)
    source = Column(String(80), default="skin-site")
    status = Column(String(40), default="success")
    total = Column(Integer, default=0)
    created = Column(Integer, default=0)
    updated = Column(Integer, default=0)
    message = Column(Text, default="")
    createdAt = Column(String(20), default="")


class SiteSetting(Base):
    __tablename__ = "site_settings"

    id = Column(Integer, primary_key=True)
    siteName = Column(String(255), default="")
    siteSubtitle = Column(String(255), default="")
    contactEmail = Column(String(255), default="")
    maintenanceMode = Column(Boolean, default=False)
    aboutAutoSync = Column(Boolean, default=True)
    updatedAt = Column(String(20), default="")


class HomepageSetting(Base):
    __tablename__ = "homepage_settings"

    id = Column(Integer, primary_key=True)
    heroTitle = Column(String(255), default="")
    heroSubtitle = Column(String(255), default="")
    announcementText = Column(Text, default="")
    featuredNewsCount = Column(Integer, default=3)
    featuredServerCount = Column(Integer, default=2)
    updatedAt = Column(String(20), default="")


class IntegrationSetting(Base):
    __tablename__ = "integration_settings"

    id = Column(Integer, primary_key=True)
    skinSiteApiBase = Column(Text, default="")
    serverStatusApiBase = Column(Text, default="")
    playerSyncCron = Column(String(80), default="0 */6 * * *")
    requestTimeoutMs = Column(Integer, default=5000)
    updatedAt = Column(String(20), default="")
