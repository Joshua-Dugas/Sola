from fastapi import FastAPI, Request, APIRouter, HTTPException, Form
from fastapi.templating import Jinja2Templates
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

router = APIRouter(
    prefix="/users",
    tags=["users"]
)

@router.get("/create", response_class=HTMLResponse)
async def display_html(request: Request):
    templates = Jinja2Templates(directory="src/templates")
    return templates.TemplateResponse("userCreation.html", {"request": request})

#Obviously passwords will be hashed and secured in the final application
class User(BaseModel):
    id: int
    username: str
    first_name: str
    last_name: str
    email: str
    password: str

#In-memory user storage to test API before including a database
users = []

#These parameters allow us to accept form data from HTML forms
@router.post("/", response_model=User)
async def create_user(username: str = Form(...), first_name: str = Form(...), 
                      last_name: str = Form(...), email: str = Form(...), password: str = Form(...)) -> User:
    id = 0 if not users else users[-1].id + 1
    user = User(id=id, username=username, first_name=first_name, last_name=last_name, email=email, password=password)
    logger.info(f"Created user with ID {id}.")
    users.append(user)
    return RedirectResponse(url="/", status_code=303)

@router.get("/{user_id}", response_model=User)
async def get_user(user_id: int) -> User:
    if user_id < len(users):
        logger.info(f"Retrieved user with ID {user_id}.")
        return users[user_id]
    else:
        logger.warning(f"User with ID {user_id} not found.")
        raise HTTPException(status_code=404, detail=f"User from User_id{user_id} not found")
    
@router.get("/login/{username}/{password}", response_model=User)
async def login(username: str, password: str) -> User:
    for user in users:
        if user.username == username and user.password == password:
            logger.info(f"User '{username}' logged in successfully.")
            return user
    logger.warning(f"Failed login attempt for username {username}.")
    raise HTTPException(status_code=401, detail=f"Invalid credentials for username {username}")