from pydantic import BaseModel, EmailStr, ConfigDict


class UserCreate(BaseModel):
    name :str
    email : EmailStr
    password: str

class UserLogin(BaseModel):
    email: EmailStr
    password: str

class UserResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id : int 
    name : str
    email : EmailStr

class UserUpdate(BaseModel):
    name: str
    email: EmailStr
    
class UserPatch(BaseModel):
    name: str | None = None
    email: EmailStr | None = None

class PostCreate(BaseModel):
    title: str
    content: str

class PostResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    title: str
    content: str
    user_id: int

class PostUpdate(BaseModel):
    title: str
    content: str

class PostPatch(BaseModel):
    title: str | None = None
    content: str | None = None

class Product(BaseModel):
    name :str
    price : float
    instock: bool

class ProductResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    name: str
    price: float
    instock: bool
    
class ProductUpdate(BaseModel):
    name: str | None = None
    price: float | None = None
    instock: bool | None = None
   
