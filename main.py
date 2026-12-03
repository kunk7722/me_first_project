from fastapi import FastAPI, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session
import models, schemas, crud, auth
from database import SessionLocal, engine

# 启动时，根据 models 自动创建表（包括新的带密码的 User 表）
models.Base.metadata.create_all(bind=engine)

app = FastAPI(title="校园二手交易平台 API")

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# ========== 阶段2：注册和登录接口 ==========
@app.post("/register", response_model=schemas.UserResponse)
def register(user: schemas.UserCreate, db: Session = Depends(get_db)):
    db_user = crud.get_user_by_username(db, username=user.username)
    if db_user:
        raise HTTPException(status_code=400, detail="用户名已存在")
    return crud.create_user(db=db, user=user)

@app.post("/login", response_model=schemas.Token)
def login(form_data: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)):
    # 注意：这里的 form_data 接收的是表单数据，不是 JSON
    user = crud.get_user_by_username(db, username=form_data.username)
    if not user or not auth.verify_password(form_data.password, user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="用户名或密码错误",
        )
    # 密码验证通过，生成 Token，把用户名塞进 "sub" 字段里
    access_token = auth.create_access_token(data={"sub": user.username})
    return {"access_token": access_token, "token_type": "bearer"}

# ========== 阶段1：商品接口 (现在 POST 接口需要登录了) ==========
@app.post("/api/products", response_model=schemas.ProductResponse)
def create_product(
    product: schemas.ProductCreate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.get_current_user) # 🌟 这里加了鉴权
):
    # 用 current_user.id 替代了以前在 JSON 里传的 user_id
    return crud.create_product(db=db, product=product, user_id=current_user.id)

@app.get("/api/products", response_model=list[schemas.ProductResponse])
def read_products(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    return crud.get_products(db)

@app.get("/api/products/{product_id}", response_model=schemas.ProductResponse)
def read_product(product_id: int, db: Session = Depends(get_db)):
    db_product = crud.get_product(db, product_id=product_id)
    if db_product is None:
        raise HTTPException(status_code=404, detail="商品不存在")
    return db_product