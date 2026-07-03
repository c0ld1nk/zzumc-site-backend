from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from ..auth import require
from app.crud.crud import add_operation_log, save_setting, singleton
from ..database import get_db
from app.models.models import AdminUser, HomepageSetting, IntegrationSetting, SiteSetting
from app.schemas.common import ApiResponse
from app.schemas.setting import HomepageSettingOut, IntegrationSettingOut, SiteSettingOut
from app.utils.utils import model_dict, now_text, ok

router = APIRouter(prefix="/api/v1/admin/settings", tags=["settings"])


@router.get("")
def get_settings(db: Session = Depends(get_db), user: AdminUser = Depends(require("settings:read"))):
    return ok({"site": model_dict(singleton(db, SiteSetting)), "homepage": model_dict(singleton(db, HomepageSetting)), "integration": model_dict(singleton(db, IntegrationSetting))})


@router.put("/site", response_model=ApiResponse[SiteSettingOut])
def save_site(payload: dict, db: Session = Depends(get_db), user: AdminUser = Depends(require("settings:update"))):
    return ok(model_dict(save_setting(db, SiteSetting, payload, user, "update-site", "site settings")))


@router.put("/homepage", response_model=ApiResponse[HomepageSettingOut])
def save_homepage(payload: dict, db: Session = Depends(get_db), user: AdminUser = Depends(require("settings:update"))):
    return ok(model_dict(save_setting(db, HomepageSetting, payload, user, "update-homepage", "homepage settings")))


@router.put("/integration", response_model=ApiResponse[IntegrationSettingOut])
def save_integration(payload: dict, db: Session = Depends(get_db), user: AdminUser = Depends(require("settings:update"))):
    return ok(model_dict(save_setting(db, IntegrationSetting, payload, user, "update-integration", "integration settings")))


@router.post("/reset")
def reset_settings(db: Session = Depends(get_db), user: AdminUser = Depends(require("settings:update"))):
    db.query(SiteSetting).delete()
    db.query(HomepageSetting).delete()
    db.query(IntegrationSetting).delete()
    db.add(SiteSetting(id=1, siteName="ZZUMC", siteSubtitle="Official Site", contactEmail="admin@zzumc.com", maintenanceMode=False, aboutAutoSync=True, updatedAt=now_text()))
    db.add(HomepageSetting(id=1, heroTitle="Build Our Pixel World", heroSubtitle="Welcome to ZZUMC", announcementText="Community event every Friday 20:00.", featuredNewsCount=3, featuredServerCount=2, updatedAt=now_text()))
    db.add(IntegrationSetting(id=1, skinSiteApiBase="https://skin.example.com/api", serverStatusApiBase="https://status.example.com/mc", playerSyncCron="0 */6 * * *", requestTimeoutMs=5000, updatedAt=now_text()))
    add_operation_log(db, user, "settings", "reset", "all settings")
    db.commit()
    return get_settings(db, user)
