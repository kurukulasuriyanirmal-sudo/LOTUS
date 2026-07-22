from fastapi import FastAPI, Request, Form
from fastapi.responses import RedirectResponse
from fastapi.templating import Jinja2Templates
from pydantic import BaseModel
from fastapi.responses import HTMLResponse

from services.excel_service import (
    get_tasks,
    add_task,
    update_task,
    delete_task,
    get_gantt
)

app = FastAPI()

templates = Jinja2Templates(directory="templates")


class Task(BaseModel):
    ID: int
    Attivita: str
    Categoria: str
    Priorita: str
    Stato: str


@app.get("/")
def home():
    return {
        "app": "Lotus Management Platform",
        "status": "running"
    }


@app.get("/tasks")
def tasks():
    return get_tasks()


@app.get("/dashboard")
def dashboard():

    tasks_list = get_tasks()

    total = len(tasks_list)

    completed = len(
        [
            t
            for t in tasks_list
            if t["Stato"] == "Completato"
        ]
    )

    pending = total - completed

    completion = 0

    if total > 0:
        completion = round(
            completed / total * 100,
            2
        )

    return {
        "project": "Lotus",
        "totalTasks": total,
        "completedTasks": completed,
        "pendingTasks": pending,
        "completionPercent": completion
    }


@app.post("/tasks")
def create_task(task: Task):

    task_data = task.model_dump()

    task_data["Data Inizio"] = ""
    task_data["Data Fine"] = ""
    task_data["%"] = 0

    saved_task = add_task(task_data)

    return {
        "message": "Task salvata",
        "task": saved_task
    }


@app.put("/tasks/{task_id}")
def update_task_status(
    task_id: int,
    status: str
):
    return update_task(
        task_id,
        status
    )


@app.delete("/tasks/{task_id}")
def remove_task(task_id: int):
    return delete_task(
        task_id
    )


@app.get("/gantt")
def gantt():
    return get_gantt()


@app.get("/ui")
def lotus_dashboard(request: Request):

    tasks_list = get_tasks()

    total = len(tasks_list)

    completed = len(
        [
            t
            for t in tasks_list
            if t["Stato"] == "Completato"
        ]
    )

    pending = total - completed

    completion = 0

    if total > 0:
        completion = round(
            completed / total * 100,
            2
        )

    return templates.TemplateResponse(
        request=request,
        name="dashboard.html",
        context={
            "total": total,
            "completed": completed,
            "pending": pending,
            "completion": completion,
            "tasks": tasks_list
        }
    )


@app.post("/create-task")
def create_task_from_ui(
    ID: int = Form(...),
    Attivita: str = Form(...),
    Categoria: str = Form(...),
    Priorita: str = Form(...),
    Stato: str = Form(...)
):

    task = {
        "ID": ID,
        "Attivita": Attivita,
        "Categoria": Categoria,
        "Priorita": Priorita,
        "Stato": Stato,
        "Data Inizio": "",
        "Data Fine": "",
        "%": 0
    }

    add_task(task)

    return RedirectResponse(
        url="/ui",
        status_code=303
    )
    
@app.get("/delete-task/{task_id}")
def delete_task_from_ui(task_id: int):

    delete_task(task_id)

    return RedirectResponse(
        url="/ui",
        status_code=303
    )
@app.get("/change-status/{task_id}/{status}")
def change_status(task_id: int, status: str):

    update_task(task_id, status)

    return RedirectResponse(
        url="/ui",
        status_code=303
    )
@app.get("/gantt-view", response_class=HTMLResponse)
def gantt_view():

    tasks = get_gantt()

    html = "<html><body><h1>LOTUS Gantt</h1>"

    for task in tasks:
        html += f"""
        <strong>{task['task']}</strong><br>
        {task['start']} → {task['end']}<br>
        {task['progress']}%
        <br><br>
        """

    html += "</body></html>"

    return HTMLResponse(content=html)