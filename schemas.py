from pydantic import BaseModel
from decimal import Decimal

# 发布商品的请求体
class ProductCreate(BaseModel):
    title: str
    description: str | None = None
    price: Decimal

# 返回给前端的商品详情
class ProductResponse(ProductCreate):
    id: int
    user_id : int

    class Config:
        from_attributes = True

# 接收传来的注册信息
class UserCreate(BaseModel):
    username: str
    password: str

# 返回给前端的安全用户信息
class UserResponse(BaseModel):
    id : int
    username : str

    class Config:
        from_attributes = True

# 密码转换成符号后返回的Token结构
class Token (BaseModel):
    access_token: str
    token_type: str