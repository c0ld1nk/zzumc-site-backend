from pydantic import BaseModel


class LoginRequest(BaseModel):
    email: str
    password: str


class LoginData(BaseModel):
    accessToken: str
    refreshToken: str
    expiresIn: int
    user: "UserOut"


class RefreshRequest(BaseModel):
    refreshToken: str

class UserOut(BaseModel):
    id: int
    name: str
    email: str
    role: str
    roleCode: str
    permissions: list = []