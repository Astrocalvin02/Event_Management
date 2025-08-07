
import os
from settings import MONGO_URL, DB_NAME
import uuid
from datetime import datetime
from pathlib import Path
from typing import List, Optional, Annotated
import motor.motor_asyncio

from fastapi import FastAPI, Request, Form, File, UploadFile, HTTPException, Depends
from fastapi.responses import HTMLResponse, RedirectResponse, FileResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from pydantic import BaseModel
from passlib.context import CryptContext
from jose import JWTError, jwt
from datetime import datetime, timedelta

# Initialize FastAPI app
app = FastAPI(title="Event Management System")

# Mount static files directory
app.mount("/static", StaticFiles(directory="static"), name="static")

# Mount images directory
app.mount("/images", StaticFiles(directory="images"), name="images")

# Set up Jinja2 templates
templates = Jinja2Templates(directory="templates")

# Security settings
SECRET_KEY = "your-secret-key-for-jwt-token-generation"
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 30

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="token")


mongo_client = motor.motor_asyncio.AsyncIOMotorClient(MONGO_URL)
db = mongo_client[DB_NAME]
users_collection = db["users"]
events_collection = db["events"]
UPLOADS_DIR = Path("static/uploads")
UPLOADS_DIR.mkdir(exist_ok=True, parents=True)

# Models
class User(BaseModel):
    id: str
    username: str
    email: str
    hashed_password: str
    full_name: Optional[str] = None
    profile_pic: Optional[str] = None
    created_events: List[str] = []
    registered_events: List[str] = []
    favorite_events: List[str] = []

class UserCreate(BaseModel):
    username: str
    email: str
    password: str
    full_name: Optional[str] = None

class Event(BaseModel):
    id: str
    title: str
    description: str
    date: str
    time: str
    location: str
    category: str
    image: Optional[str] = None
    creator_id: str
    status: str = "Open"  # Open, Closed, Cancelled
    is_featured: bool = False
    attendees: List[str] = []
    created_at: str
    updated_at: str

class EventCreate(BaseModel):
    title: str
    description: str
    date: str
    time: str
    location: str
    category: str

class Token(BaseModel):
    access_token: str
    token_type: str

class TokenData(BaseModel):
# Add pass to avoid indentation error
    pass

# Async MongoDB helpers
async def get_users():
    users = []
    async for user in users_collection.find():
        users.append(user)
    return users

async def save_user(user):
    await users_collection.replace_one({"id": user["id"]}, user, upsert=True)

async def get_events():
    events = []
    async for event in events_collection.find():
        events.append(event)
    return events

async def save_event(event):
    await events_collection.replace_one({"id": event["id"]}, event, upsert=True)


# Helper to get user by username
async def get_user_by_username(username):
    return await users_collection.find_one({"username": username})

# Helper functions

def verify_password(plain_password, hashed_password):
    return pwd_context.verify(plain_password, hashed_password)

def get_password_hash(password):
    return pwd_context.hash(password)

async def authenticate_user(username: str, password: str):
    user = await get_user_by_username(username)
    if not user:
        return False
    if not verify_password(password, user["hashed_password"]):
        return False
    return user

def create_access_token(data: dict, expires_delta: Optional[timedelta] = None):
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(minutes=15)
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    return encoded_jwt

async def get_current_user(request: Request, raise_exception: bool = True):
    credentials_exception = HTTPException(
        status_code=401,
        detail="Not authenticated",
        headers={"WWW-Authenticate": "Bearer"},
    )
    
    # First try to get token from cookie
    token = request.cookies.get("access_token")
    
    # If not in cookie, try to get from authorization header
    if not token:
        authorization = request.headers.get("Authorization")
        if not authorization:
            if raise_exception:
                raise credentials_exception
            else:
                return None
        scheme, token = authorization.split()
        if scheme.lower() != "bearer":
            if raise_exception:
                raise credentials_exception
            else:
                return None
    else:
        # If from cookie, remove the 'Bearer ' prefix
        if token.startswith("Bearer "):
            token = token[7:]
    
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        username: str = payload.get("sub")
        if username is None:
            if raise_exception:
                raise credentials_exception
            else:
                return None
        token_data = TokenData(username=username)
    except JWTError:
        if raise_exception:
            raise credentials_exception
        else:
            return None
    
    user = await get_user_by_username(token_data.username)
    if user is None:
        if raise_exception:
            raise credentials_exception
        else:
            return None
    return user

def get_current_user_optional(request: Request):
    return get_current_user(request, raise_exception=False)

# Routes
@app.get("/", response_class=HTMLResponse)
async def home(request: Request):
    events = await get_events()
    featured_events = [event for event in events if event.get("is_featured")]
    upcoming_events = [event for event in events if event.get("status") == "Open" and 
                      datetime.strptime(event.get("date", "1970-01-01"), "%Y-%m-%d") >= datetime.now()]
    # Sort upcoming events by date
    upcoming_events.sort(key=lambda x: datetime.strptime(x.get("date", "1970-01-01"), "%Y-%m-%d"))
    return templates.TemplateResponse(
        "index.html", 
        {"request": request, "featured_events": featured_events[:4], "upcoming_events": upcoming_events[:8]}
    )

@app.get("/login", response_class=HTMLResponse)
async def login_page(request: Request):
    return templates.TemplateResponse("login.html", {"request": request})

@app.post("/token")
async def login_for_access_token(form_data: Annotated[OAuth2PasswordRequestForm, Depends()]):
    user = await authenticate_user(form_data.username, form_data.password)
    if not user:
        raise HTTPException(
            status_code=401,
            detail="Incorrect username or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    access_token_expires = timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = create_access_token(
        data={"sub": user["username"]}, expires_delta=access_token_expires
    )
    # Set the token in a cookie and redirect to home page
    response = RedirectResponse(url="/", status_code=303)
    response.set_cookie(key="access_token", value=f"Bearer {access_token}", httponly=True)
    return response

@app.get("/register", response_class=HTMLResponse)
async def register_page(request: Request):
    return templates.TemplateResponse("register.html", {"request": request})

@app.post("/register")
async def register_user(username: str = Form(...), email: str = Form(...), 
                      password: str = Form(...), full_name: str = Form(None)):
    existing = await get_user_by_username(username)
    if existing:
        raise HTTPException(status_code=400, detail="Username already registered")
    user_id = str(uuid.uuid4())
    new_user = {
        "id": user_id,
        "username": username,
        "email": email,
        "hashed_password": get_password_hash(password),
        "full_name": full_name,
        "profile_pic": None,
        "created_events": [],
        "registered_events": [],
        "favorite_events": []
    }
    await save_user(new_user)
    access_token_expires = timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = create_access_token(
        data={"sub": username}, expires_delta=access_token_expires
    )
    response = RedirectResponse(url="/", status_code=303)
    response.set_cookie(key="access_token", value=f"Bearer {access_token}", httponly=True)
    return response

@app.get("/create-event", response_class=HTMLResponse)
async def create_event_page(request: Request, current_user: Annotated[dict, Depends(get_current_user)]):
    return templates.TemplateResponse("create_event.html", {"request": request, "user": current_user})

@app.post("/create-event")
async def create_event(
    request: Request,
    current_user: Annotated[dict, Depends(get_current_user)],
    title: str = Form(...),
    description: str = Form(...),
    category: str = Form(...),
    start_date: str = Form(...),
    start_time: str = Form(...),
    end_date: str = Form(...),
    end_time: str = Form(...),
    timezone: str = Form(...),
    location_type: str = Form(...),
    venue: Optional[str] = Form(None),
    address: Optional[str] = Form(None),
    city: Optional[str] = Form(None),
    state: Optional[str] = Form(None),
    zip: Optional[str] = Form(None),
    country: Optional[str] = Form(None),
    online_link: Optional[str] = Form(None),
    online_instructions: Optional[str] = Form(None),
    image: UploadFile = File(None),
    capacity: Optional[int] = Form(None),
    registration_deadline_date: Optional[str] = Form(None),
    registration_deadline_time: Optional[str] = Form(None),
    visibility: str = Form("public"),
    organizer_notes: Optional[str] = Form(None)
):
    # Validate required fields
    if not title or not description or not category or not start_date or not start_time or not end_date or not end_time or not timezone or not location_type:
        return templates.TemplateResponse("create_event.html", {"request": request, "user": current_user, "error": "Please fill in all required fields."})

    event_id = str(uuid.uuid4())

    # Handle image upload
    image_path = None
    if image and image.filename:
        file_extension = os.path.splitext(image.filename)[1]
        image_name = f"{event_id}{file_extension}"
        image_path = f"uploads/{image_name}"
        file_location = UPLOADS_DIR / image_name
        with open(file_location, "wb") as file_object:
            file_object.write(await image.read())

    now = datetime.now().isoformat()
    location = ""
    if location_type == "venue":
        location_parts = [venue, address, city, state, zip, country]
        location = ", ".join([part for part in location_parts if part])
    elif location_type == "online":
        location = f"Online: {online_link}"
    elif location_type == "hybrid":
        venue_parts = [venue, address, city, state, zip, country]
        venue_str = ", ".join([part for part in venue_parts if part])
        location = f"Hybrid: {venue_str} and Online"
    date = f"{start_date} to {end_date}"
    time = f"{start_time} - {end_time} {timezone}"
    registration_deadline = None
    if registration_deadline_date and registration_deadline_time:
        registration_deadline = f"{registration_deadline_date} {registration_deadline_time}"
    new_event = {
        "id": event_id,
        "title": title,
        "description": description,
        "date": date,
        "time": time,
        "location": location,
        "location_type": location_type,
        "category": category,
        "image": image_path,
        "creator_id": current_user["id"],
        "status": "Open",
        "is_featured": False,
        "capacity": capacity,
        "registration_deadline": registration_deadline,
        "visibility": visibility,
        "organizer_notes": organizer_notes,
        "attendees": [],
        "created_at": now,
        "updated_at": now
    }
    await events_collection.insert_one(new_event)
    # Update user's created_events in DB
    await users_collection.update_one({"id": current_user["id"]}, {"$push": {"created_events": event_id}})
    return RedirectResponse(url=f"/event/{event_id}", status_code=303)

@app.get("/event/{event_id}", response_class=HTMLResponse)
async def event_details(request: Request, event_id: str, current_user: Annotated[Optional[dict], Depends(get_current_user_optional)]):
    try:
        events = get_events()
        event = next((e for e in events if e["id"] == event_id), None)
        if not event:
            return templates.TemplateResponse(
                "event_details.html",
                {"request": request, "event": None, "creator": None, "related_events": [], "user": current_user, "error": "Event not found."}
            )
        users = get_users()
        creator = next((u for u in users if u["id"] == event["creator_id"]), None)
        related_events = [e for e in events if e["category"] == event["category"] and e["id"] != event_id][:3]
        return templates.TemplateResponse(
            "event_details.html",
            {"request": request, "event": event, "creator": creator, "related_events": related_events, "user": current_user}
        )
    except Exception as e:
        return templates.TemplateResponse(
            "event_details.html",
            {"request": request, "event": None, "creator": None, "related_events": [], "user": current_user, "error": f"An error occurred: {str(e)}"}
        )

@app.get("/events", response_class=HTMLResponse)
async def events_page(request: Request, current_user: Annotated[Optional[dict], Depends(get_current_user_optional)], category: Optional[str] = None, status: Optional[str] = None, page: int = 1):
    events = get_events()
    
    # Filter by category if provided
    if category:
        events = [e for e in events if e["category"] == category]
    
    # Filter by status if provided
    if status:
        events = [e for e in events if e["status"] == status]
    
    # Get all categories for filter options
    categories = list(set(e["category"] for e in get_events()))
    
    # Pagination
    items_per_page = 9  # Number of events per page
    total_items = len(events)
    total_pages = max(1, (total_items + items_per_page - 1) // items_per_page)  # Ceiling division
    
    # Ensure page is within valid range
    current_page = max(1, min(page, total_pages))
    
    # Get events for current page
    start_idx = (current_page - 1) * items_per_page
    end_idx = start_idx + items_per_page
    paginated_events = events[start_idx:end_idx]
    
    return templates.TemplateResponse(
        "events.html", 
        {
            "request": request, 
            "events": paginated_events, 
            "categories": categories, 
            "selected_category": category, 
            "selected_status": status,
            "current_page": current_page,
            "total_pages": total_pages,
            "user": current_user
        }
    )

@app.get("/dashboard", response_class=HTMLResponse)
async def dashboard(request: Request, current_user: Annotated[dict, Depends(get_current_user)]):
    
    events = get_events()
    
    # Get user's created events
    created_events = [e for e in events if e["creator_id"] == current_user["id"]]
    
    # Get user's registered events
    registered_events = [e for e in events if current_user["id"] in e["attendees"]]
    
    # Get user's favorite events
    favorite_events = [e for e in events if e["id"] in current_user["favorite_events"]]
    
    return templates.TemplateResponse(
        "dashboard.html", 
        {"request": request, "user": current_user, "created_events": created_events, 
         "registered_events": registered_events, "favorite_events": favorite_events}
    )

@app.post("/register-event/{event_id}")
async def register_for_event(request: Request, event_id: str, current_user: Annotated[dict, Depends(get_current_user)]):
    try:
        event = await events_collection.find_one({"id": event_id})
        if not event:
            return templates.TemplateResponse(
                "event_details.html",
                {"request": request, "event": None, "creator": None, "related_events": [], "user": current_user, "error": "Event not found."}
            )
        if event["status"] != "Open":
            return templates.TemplateResponse(
                "event_details.html",
                {"request": request, "event": event, "creator": None, "related_events": [], "user": current_user, "error": "Event is not open for registration."}
            )
        if current_user["id"] in event["attendees"]:
            return templates.TemplateResponse(
                "event_details.html",
                {"request": request, "event": event, "creator": None, "related_events": [], "user": current_user, "error": "Already registered for this event."}
            )
        # Update event attendees
        await events_collection.update_one({"id": event_id}, {"$push": {"attendees": current_user["id"]}})
        # Update user's registered events
        await users_collection.update_one({"id": current_user["id"]}, {"$push": {"registered_events": event_id}})
        return RedirectResponse(url=f"/event/{event_id}", status_code=303)
    except Exception as e:
        return templates.TemplateResponse(
            "event_details.html",
            {"request": request, "event": None, "creator": None, "related_events": [], "user": current_user, "error": f"An error occurred: {str(e)}"}
        )

@app.post("/favorite-event/{event_id}")
async def favorite_event(event_id: str, current_user: Annotated[dict, Depends(get_current_user)]):
    event = await events_collection.find_one({"id": event_id})
    if not event:
        raise HTTPException(status_code=404, detail="Event not found")
    user = await users_collection.find_one({"id": current_user["id"]})
    if event_id in user.get("favorite_events", []):
        await users_collection.update_one({"id": current_user["id"]}, {"$pull": {"favorite_events": event_id}})
    else:
        await users_collection.update_one({"id": current_user["id"]}, {"$push": {"favorite_events": event_id}})
    return RedirectResponse(url=f"/event/{event_id}", status_code=303)

@app.get("/profile", response_class=HTMLResponse)
async def profile(request: Request, current_user: Annotated[dict, Depends(get_current_user)]):
    return templates.TemplateResponse("profile.html", {"request": request, "user": current_user})

@app.post("/update-profile")
async def update_profile(
    request: Request,
    current_user: Annotated[dict, Depends(get_current_user)],
    email: str = Form(...),
    full_name: str = Form(None),
    profile_pic: UploadFile = File(None)
):
    # Handle profile picture upload
    profile_pic_path = current_user.get("profile_pic")
    if profile_pic and profile_pic.filename:
        file_extension = os.path.splitext(profile_pic.filename)[1]
        pic_name = f"profile_{current_user['id']}{file_extension}"
        profile_pic_path = f"uploads/{pic_name}"
        file_location = UPLOADS_DIR / pic_name
        with open(file_location, "wb") as file_object:
            file_object.write(await profile_pic.read())
    update_fields = {"email": email, "full_name": full_name}
    if profile_pic_path:
        update_fields["profile_pic"] = profile_pic_path
    await users_collection.update_one({"id": current_user["id"]}, {"$set": update_fields})
    return RedirectResponse(url="/profile", status_code=303)

@app.get("/logout")
async def logout():
    response = RedirectResponse(url="/", status_code=303)
    response.delete_cookie("access_token")
    return response

# Run the application
if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="127.0.0.1", port=9000, reload=True)