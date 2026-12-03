from fastapi import APIRouter, Depends, HTTPException, BackgroundTasks, status
from sqlalchemy.orm import Session
from security import hash_password, verify_password ,create_access_token
import models
import schemas
from database import get_db
from dependencies import get_current_user ,get_admin_user

router = APIRouter(
    prefix="/users",
    tags=["Users"]
)
def send_welcome_notification(email: str):
    with open("notifications.txt", "a") as file:
        file.write(f"Welcome! Your account was created: {email}\n")

def log_user_registration(email: str):
    with open("activity.log", "a") as file:
        file.write(f"New user registered: {email}\n")

def generate_user_report(email: str):
    with open("user_reports.txt", "a") as file:
        file.write(f"Registration report generated for: {email}\n")

@router.post("/",response_model=schemas.UserResponse)
def create_user(
    user:schemas.UserCreate,
    background_tasks : BackgroundTasks,
    db:Session=Depends (get_db),
    ):
    db_user = models.User(
        name = user.name,
        email = user.email,
        password_hash=hash_password(user.password)
    )
    try:
        db.add(db_user)
        db.commit()
        db.refresh(db_user)

    except Exception:
        db.rollback()
        raise

    background_tasks.add_task(
        send_welcome_notification,
        db_user.email
    )
    background_tasks.add_task(
    log_user_registration,
    db_user.email
)

    background_tasks.add_task(
    generate_user_report,
    db_user.email
)
    return db_user

@router.get("/",response_model=list[schemas.UserResponse])
def get_users (db:Session = Depends(get_db)):
    users = db.query(models.User).all()
    return users

@router.get("/me", response_model=schemas.UserResponse)
def read_current_user(
    current_user: models.User = Depends(get_current_user)
):
    return current_user

@router.get("/{user_id}",response_model=schemas.UserResponse)
def get_user(user_id:int,db:Session = Depends(get_db)):
    user = db.query(models.User).filter(models.User.id == user_id).first()

    if user is None:
      raise HTTPException(
          status_code=404,
          detail="User not found"
      )
    return user

@router.delete("/{user_id}")
def delete_user(user_id: int, db: Session = Depends(get_db)):
    user = db.query(models.User).filter(
        models.User.id == user_id
    ).first()

    if user is None:
        raise HTTPException(
            status_code=404,
            detail="User not found"
        )

    posts = db.query(models.Post).filter(
        models.Post.user_id == user_id
    ).first()

    if posts is not None:
        raise HTTPException(
            status_code=409,
            detail="Cannot delete user because they still have posts"
        )

    db.delete(user)
    db.commit()

    return {"detail": "User deleted successfully"}

@router.put("/{user_id}",response_model=schemas.UserResponse)
def update_user(
    user_id:int,
    user_data: schemas.UserUpdate,
    db:Session = Depends(get_db)
):
    user = db.query(models.User).filter(
        models.User.id == user_id
    ).first()

    if user is None:
        raise HTTPException(
            status_code=404,
            detail="user not found"
        )
    user.name = user_data.name
    user.email = user_data.email

    db.commit()
    db.refresh(user)

    return user

@router.patch("/{user_id}", response_model=schemas.UserResponse)
def patch_user(
    user_id: int,
    user_data: schemas.UserPatch,
    db: Session = Depends(get_db)
):
    user = db.query(models.User).filter(
        models.User.id == user_id
    ).first()

    if user is None:
        raise HTTPException(
            status_code=404,
            detail="User not found"
        )

    update_data = user_data.model_dump(exclude_unset=True)

    for field, value in update_data.items():
        if value is None:
            raise HTTPException(
                status_code=422,
                detail=f"{field} cannot be null"
            )

        setattr(user, field, value)

    db.commit()
    db.refresh(user)

    return user

@router.get("/{user_id}/posts", response_model=list[schemas.PostResponse])
def get_user_posts(user_id: int, db: Session = Depends(get_db)):
    user = db.query(models.User).filter(
        models.User.id == user_id
    ).first()

    if user is None:
        raise HTTPException(
            status_code=404,
            detail="User not found"
        )
    return user.posts

@router.post("/login")
def login(user: schemas.UserLogin, db: Session = Depends(get_db)):

    db_user = db.query(models.User).filter(
        models.User.email == user.email
    ).first()

    if not db_user or not db_user.password_hash:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password"
        )

    if not verify_password(user.password, db_user.password_hash):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password"
        )

    access_token = create_access_token(
    data={"sub": str(db_user.id)}
    )

    return {
    "access_token": access_token,
    "token_type": "bearer"
    }

@router.get("/admin/all", response_model=list[schemas.UserResponse])
def get_all_users(
    db: Session = Depends(get_db),
    admin_user: models.User = Depends(get_admin_user)
):
    return db.query(models.User).all()
