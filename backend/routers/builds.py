"""
routers/builds.py – Build and deploy endpoints.
"""
from fastapi import APIRouter, HTTPException
from models import BuildRecord
from services import build_service, project_service

router = APIRouter()


@router.get("/{project_id}/builds", response_model=list[BuildRecord])
def list_builds(project_id: str):
    try:
        project_service.get_project(project_id)
    except FileNotFoundError as e:
        raise HTTPException(status_code=404, detail=str(e))
    return build_service.list_builds(project_id)


@router.get("/{project_id}/builds/{build_id}", response_model=BuildRecord)
def get_build(project_id: str, build_id: str):
    try:
        return build_service.get_build(project_id, build_id)
    except FileNotFoundError as e:
        raise HTTPException(status_code=404, detail=str(e))


@router.post("/{project_id}/build", response_model=BuildRecord, status_code=201)
def trigger_build(project_id: str):
    try:
        project = project_service.get_project(project_id)
    except FileNotFoundError as e:
        raise HTTPException(status_code=404, detail=str(e))
    return build_service.run_build(project_id, project.build_command)


@router.post("/{project_id}/deploy/{build_id}", response_model=BuildRecord)
def deploy(project_id: str, build_id: str):
    try:
        project = project_service.get_project(project_id)
        return build_service.deploy_build(
            project_id, project.name, project.output_dir, build_id
        )
    except FileNotFoundError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
