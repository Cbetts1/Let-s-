"""
routers/projects.py – Project CRUD endpoints.
"""
from fastapi import APIRouter, HTTPException
from models import ProjectCreate, ProjectMeta, ProjectUpdate
from services import project_service

router = APIRouter()


@router.get("", response_model=list[ProjectMeta])
def list_projects():
    return project_service.list_projects()


@router.post("", response_model=ProjectMeta, status_code=201)
def create_project(data: ProjectCreate):
    # Check for name collision
    existing = [p.name for p in project_service.list_projects()]
    if data.name in existing:
        raise HTTPException(status_code=409, detail=f"Project {data.name!r} already exists")
    return project_service.create_project(data)


@router.get("/{project_id}", response_model=ProjectMeta)
def get_project(project_id: str):
    try:
        return project_service.get_project(project_id)
    except FileNotFoundError as e:
        raise HTTPException(status_code=404, detail=str(e))


@router.patch("/{project_id}", response_model=ProjectMeta)
def update_project(project_id: str, data: ProjectUpdate):
    try:
        return project_service.update_project(project_id, data)
    except FileNotFoundError as e:
        raise HTTPException(status_code=404, detail=str(e))


@router.delete("/{project_id}", status_code=204)
def delete_project(project_id: str):
    try:
        project_service.delete_project(project_id)
    except FileNotFoundError as e:
        raise HTTPException(status_code=404, detail=str(e))
