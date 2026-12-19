from dotenv import load_dotenv
load_dotenv()
import os
import jwt #A JWT is a small signed text that holds a few facts.
from datetime import datetime,timedelta,timezone,date
#OAuth2PasswordRequestForm is a standard login form.
from fastapi.security import OAuth2PasswordRequestForm, OAuth2PasswordBearer

import bcrypt

from fastapi import FastAPI, Depends,HTTPException
from fastapi.responses import FileResponse
from pydantic import BaseModel, ConfigDict,Field
from sqlalchemy import create_engine,Column,Integer,String,ForeignKey,Text,Date
from sqlalchemy.orm import declarative_base,sessionmaker,Session

#---Datebase setup---

#connect DB file by create engine
DATABASE_URL = os.environ.get("DATABASE_URL", "sqlite:///./jobs.db")
if DATABASE_URL.startswith("postgres://"):
    DATABASE_URL = DATABASE_URL.replace("postgres://", "postgresql://", 1)

connect_args = {"check_same_thread": False} if DATABASE_URL.startswith("sqlite") else {}
engine = create_engine(DATABASE_URL, connect_args=connect_args)
#A session is a short conversation with the database
SessionLocal = sessionmaker(bind=engine, autoflush=False)

Base = declarative_base()
#primary_key=True means each job gets its own 
#create table if soednt still exist by base.cretae_all

#hashed_password. We store a scrambled password, never the real one.
class UserDB(Base) :
    __tablename__ = "users"
    id = Column(Integer,primary_key = True,index=True)
    email= Column(String,unique= True,nullable= False,index=True)
    hashed_password = Column(String,nullable=False)

class JobDB(Base):
    __tablename__ = "jobs"
    id = Column(Integer, primary_key=True, index=True)
    company = Column(String, nullable=False)
    role = Column(String, nullable=False)
    status = Column(String, nullable=False, default="applied")
    user_id = Column(Integer,ForeignKey("users.id"),nullable=True)
    notes = Column(Text, nullable=True)
    interview_date = Column(Date, nullable=True)
Base.metadata.create_all(bind=engine)

#et_db() opens a database session for each request and closes it afterwards.
def get_db(): 
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

#secret_key:Only your server knows it
SECRET_KEY =os.environ["SECRET_KEY"]
ALGORITHM ="HS256"

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="login")
'''get_current_user reads the token from the request, 
  checks the signature and expiry, finds the user, and returns them.'''
def get_current_user(token: str = Depends(oauth2_scheme), db: Session = Depends(get_db)):
    error = HTTPException(
        status_code=401,
        detail="Invalid or expired token",
        headers={"WWW-Authenticate": "Bearer"},
    )
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        user_id = int(payload["sub"])
    except (jwt.PyJWTError, KeyError, ValueError):
        raise error
    user = db.get(UserDB, user_id)
    if user is None:
        raise error
    return user

 

app=FastAPI()
#jobs = [] #temporary storage

class JobIn(BaseModel):
    company: str
    role: str
    status: str= "applied"
    notes: str | None = None
    interview_date: date | None = None
    
class JobOut(JobIn):
    id: int
    model_config= ConfigDict(from_attributes=True)


@app.get("/")
def home():
    return {"message": "Job Tracker is running"}

@app.get("/jobs", response_model=list[JobOut])
#list_jobs now reads every row with db.query(JobDB)
def list_jobs(db: Session = Depends(get_db),user: UserDB= Depends(get_current_user)):
    return db.query(JobDB) .filter(JobDB.user_id == user.id).all()

@app.post("/jobs", response_model=JobOut)
def add_job(job: JobIn, db: Session = Depends(get_db), user: UserDB = Depends(get_current_user)):
    new_job = JobDB(**job.model_dump(), user_id= user.id)
    db.add(new_job) #stage it
    db.commit() #commit->save it for real
    db.refresh(new_job) # load it
    return new_job

class StatusUpdate(BaseModel):
    status: str

#PUT is the request type used for changing existing data
@app.put("/jobs/{job_id}", response_model=JobOut)
def update_status(job_id: int, update: StatusUpdate, db: Session = Depends(get_db), user: UserDB = Depends(get_current_user)):
    job = db.query(JobDB).filter(JobDB.id == job_id, JobDB.user_id == user.id).first()
    if job is None:
        raise HTTPException(status_code=404, detail="Job not found")
    job.status = update.status
    db.commit()
    db.refresh(job)
    return job
'''jobs/{job_id} puts the job's number in the address. Visiting /jobs/2 sets job_id to 2.
.filter(JobDB.id == job_id).first() finds that one row, or gives None if it doesn't exist.
If there's no such job, we return a 404 error with a clear message, instead of crashing.
Otherwise we change the status, commit to save it, and return the updated job.'''

#db.delete(job) marks the row for removal
#DELETE is the request type for removing data.

class JobUpdate(BaseModel):
    company : str | None = None
    roll: str | None = None

    status : str | None = None
    notes : str | None = None
    interview_date : str | None = None


@app.delete("/jobs/{job_id}")
def delete_job(job_id: int, db: Session = Depends(get_db), user: UserDB = Depends(get_current_user)):
    job = db.query(JobDB).filter(JobDB.id == job_id, JobDB.user_id == user.id).first()
    if job is None:
        raise HTTPException(status_code=404, detail="Job not found")
    db.delete(job)
    db.commit()
    return {"message": "Job deleted"}

@app.get("/app")
def web_page():
    return FileResponse("index.html")

class SignupIn(BaseModel):
    email: str
    password: str = Field(min_length=6,max_length= 72)#The 72 limit is a bcrypt rule.

class UserOut(BaseModel):
    id: int
    email: str
    model_config = ConfigDict(from_attributes= True)

@app.post("/signup",response_model=UserOut)
def signup(data: SignupIn,db: Session = Depends(get_db)):
    email = data.email.strip().lower()
    #.strip().lower() cleans the email, so Test@Mail.com and test@mail.com
    existing = db.query(UserDB).filter(UserDB.email == email).first()
    if existing:
        raise HTTPException(status_code=400, detail="Email already registered")
    #bcrypt.gensalt() adds random data to each hash, so two users with the same password get different hashes.
    hashed = bcrypt.hashpw(data.password.encode("utf-8"), bcrypt.gensalt()).decode("utf-8")
    user = UserDB(email=email, hashed_password=hashed)
    db.add(user)
    db.commit()
    db.refresh(user)
    return user



def create_token(user_id: int) ->str:
    payload = {
        "sub": str(user_id),
        "exp": datetime.now(timezone.utc)+ timedelta(hours=12),
    }
    return jwt.encode(payload,SECRET_KEY,algorithm=ALGORITHM)

class TokenOut(BaseModel):
    access_token: str
    token_type: str

@app.post("/login",response_model=TokenOut)
def login(form: OAuth2PasswordRequestForm = Depends(),db: Session =Depends(get_db)):
    email= form.username.strip().lower()
    user = db.query(UserDB).filter(UserDB.email==email).first()
    #bcrypt.checkpw hashes the typed password and compares it with the stored hash
    password_ok = user is not None and bcrypt.checkpw(
        form.password.encode("utf-8"), user.hashed_password.encode("utf-8")
    )
    if not password_ok :
        raise HTTPException(status_code=401,detail="Incorrect email or password")
    return {"access_token": create_token(user.id), "token_type": "bearer"}

@app.patch("/jobs/{job_id}", response_model=JobOut)
def update_job(job_id: int, update: JobUpdate,
               db: Session = Depends(get_db),
               user: UserDB = Depends(get_current_user)):
    job = db.query(JobDB).filter(JobDB.id == job_id, JobDB.user_id == user.id).first()
    if job is None:
        raise HTTPException(status_code=404, detail="Job not found")

    changes = update.model_dump(exclude_unset=True)#model_dump(exclude_unset=True) returns only the fields the client actually sent

    for field in ("company", "role", "status"):
        if field in changes and not changes[field]:
            raise HTTPException(status_code=400, detail=f"{field} cannot be empty")

    for field, value in changes.items():
        setattr(job, field, value)

    db.commit()#saves it to db
    db.refresh(job) #reloads the row
    return job