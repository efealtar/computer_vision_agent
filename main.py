from contextlib import asynccontextmanager
from typing import Optional

from fastapi import FastAPI, Form, Request
from fastapi.responses import RedirectResponse
from fastapi.staticfiles import StaticFiles
from sqlmodel import Field, Session, SQLModel, create_engine, select
from starlette.templating import Jinja2Templates

# --- SQLite / SQLModel ---
engine = create_engine("sqlite:///todo.db", connect_args={"check_same_thread": False})


class Todo(SQLModel, table=True):
    id: int | None = Field(default=None, primary_key=True)
    title: str
    done: bool = False
    note: Optional[str] = None


@asynccontextmanager
async def lifespan(app: FastAPI):
    # startup logic
    SQLModel.metadata.create_all(engine)
    yield
    # shutdown logic (none here)


app = FastAPI(lifespan=lifespan)

# --- templates & static files ---
templates = Jinja2Templates(directory="templates")
app.mount("/static", StaticFiles(directory="static"), name="static")


def get_session() -> Session:
    return Session(engine)


# --- routes ---
@app.get("/")
def home(request: Request):
    with get_session() as s:
        todos = list(s.exec(select(Todo)))
    return templates.TemplateResponse(
        "index.html", {"request": request, "todos": todos}
    )


@app.post("/add")
def add_todo(title: str = Form(...), note: Optional[str] = Form(None)):
    with get_session() as s:
        t = Todo(title=title.strip(), note=(note or "").strip() or None)
        s.add(t)
        s.commit()
    return RedirectResponse("/", status_code=303)


@app.post("/toggle/{todo_id}")
def toggle(todo_id: int):
    with get_session() as s:
        t = s.get(Todo, todo_id)
        if t:
            t.done = not t.done
            s.add(t)
            s.commit()
    return RedirectResponse("/", status_code=303)


@app.post("/delete/{todo_id}")
def delete(todo_id: int):
    with get_session() as s:
        t = s.get(Todo, todo_id)
        if t:
            s.delete(t)
            s.commit()
    return RedirectResponse("/", status_code=303)


@app.post("/edit/{todo_id}")
def edit(todo_id: int, title: str = Form(...), note: Optional[str] = Form(None)):
    with get_session() as s:
        t = s.get(Todo, todo_id)
        if t:
            t.title = title.strip()
            t.note = (note or "").strip() or None
            s.add(t)
            s.commit()
    return RedirectResponse("/", status_code=303)
