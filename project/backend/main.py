from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Optional
from dotenv import load_dotenv
import os
from mongoengine import connect, Document, StringField, BooleanField, ObjectIdField
from bson import ObjectId

load_dotenv()

# --- Database Setup ---
MONGO_URI = os.getenv("MONGO_URI", "mongodb://localhost:27017/")
DB_NAME = os.getenv("DB_NAME", "todo_db")

try:
    connect(db=DB_NAME, host=MONGO_URI)
    print(f"Connected to MongoDB database: {DB_NAME}")
except Exception as e:
    print(f"Error connecting to MongoDB: {e}")
    # In a real app, you might want to exit or implement retry logic

# --- Pydantic Models (for request/response validation) ---
class TodoBase(BaseModel):
    text: str
    completed: bool = False

class TodoCreate(TodoBase):
    pass

class TodoUpdate(BaseModel):
    text: Optional[str] = None
    completed: Optional[bool] = None

class TodoInDB(TodoBase):
    id: str

    class Config:
        populate_by_name = True


# --- MongoDB Document Model ---
class Todo(Document):
    text = StringField(required=True)
    completed = BooleanField(default=False)

    meta = {
        'collection': 'todos'
    }

# --- FastAPI App Initialization ---
app = FastAPI(
    title="Todo API",
    description="API for managing todo items.",
    version="1.0.0"
)

# --- CORS Configuration ---
# Allow all origins for development. In production, restrict this to your frontend's domain.
origins = ["*"]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# --- API Endpoints ---
@app.post('/todos', response_model=TodoInDB, status_code=201, tags=['Todos'])
async def create_todo(todo_in: TodoCreate):
    try:
        new_todo = Todo(text=todo_in.text, completed=todo_in.completed)
        new_todo.save()
        # Convert MongoDB _id to string for Pydantic serialization
        return TodoInDB(
            id=str(new_todo.id),
            text=new_todo.text,
            completed=new_todo.completed
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Database error: {e}")

@app.get('/todos', response_model=List[TodoInDB], tags=['Todos'])
async def get_todos():
    try:
        todos_db = Todo.objects().all()
        # Convert MongoDB documents to Pydantic models
        return [TodoInDB(
            id=str(todo.id),
            text=todo.text,
            completed=todo.completed
        ) for todo in todos_db]
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Database error: {e}")

@app.put('/todos/{id}', response_model=TodoInDB, tags=['Todos'])
async def update_todo(id: str, todo_update: TodoUpdate):
    if not ObjectId.is_valid(id):
        raise HTTPException(status_code=400, detail="Invalid todo ID format")
    
    try:
        mongo_id = ObjectId(id)
        todo = Todo.objects(id=mongo_id).first()
        if not todo:
            raise HTTPException(status_code=404, detail="Todo not found")

        # Update fields if they are provided
        if todo_update.text is not None:
            todo.text = todo_update.text
        if todo_update.completed is not None:
            todo.completed = todo_update.completed
        
        todo.save()
        # Convert MongoDB _id to string for Pydantic serialization
        return TodoInDB(
            id=str(todo.id),
            text=todo.text,
            completed=todo.completed
        )
    except HTTPException as e:
        raise e
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Database error: {e}")

@app.delete('/todos/{id}', status_code=204, tags=['Todos'])
async def delete_todo(id: str):
    if not ObjectId.is_valid(id):
        raise HTTPException(status_code=400, detail="Invalid todo ID format")

    try:
        mongo_id = ObjectId(id)
        todo = Todo.objects(id=mongo_id).first()
        if not todo:
            raise HTTPException(status_code=404, detail="Todo not found")
        
        todo.delete()
        return
    except HTTPException as e:
        raise e
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Database error: {e}")

@app.get('/')
async def read_root():
    return {"message": "Welcome to the Todo API! Visit /docs for documentation."}

if __name__ == "__main__":
    import uvicorn
    port = int(os.environ.get("PORT", 8000))
    uvicorn.run(app, host="0.0.0.0", port=port)
