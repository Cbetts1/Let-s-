"""
routers/files.py – File management inside a project.
"""
from fastapi import APIRouter, HTTPException, Response
from models import FileNode, FileWrite
from services import file_service

router = APIRouter()


@router.get("/{project_id}/files", response_model=list[FileNode])
def get_file_tree(project_id: str):
    try:
        return file_service.get_file_tree(project_id)
    except FileNotFoundError as e:
        raise HTTPException(status_code=404, detail=str(e))


@router.get("/{project_id}/files/{file_path:path}")
def read_file(project_id: str, file_path: str):
    try:
        content = file_service.read_file(project_id, file_path)
        return {"path": file_path, "content": content}
    except FileNotFoundError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except IsADirectoryError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except PermissionError as e:
        raise HTTPException(status_code=403, detail=str(e))


@router.put("/{project_id}/files/{file_path:path}", status_code=204)
def write_file(project_id: str, file_path: str, body: FileWrite):
    try:
        file_service.write_file(project_id, file_path, body.content)
    except FileNotFoundError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except PermissionError as e:
        raise HTTPException(status_code=403, detail=str(e))
    return Response(status_code=204)


@router.delete("/{project_id}/files/{file_path:path}", status_code=204)
def delete_file(project_id: str, file_path: str):
    try:
        file_service.delete_file(project_id, file_path)
    except FileNotFoundError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except PermissionError as e:
        raise HTTPException(status_code=403, detail=str(e))
    return Response(status_code=204)


@router.post("/{project_id}/mkdir/{dir_path:path}", status_code=204)
def create_folder(project_id: str, dir_path: str):
    try:
        file_service.create_folder(project_id, dir_path)
    except FileNotFoundError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except PermissionError as e:
        raise HTTPException(status_code=403, detail=str(e))
    return Response(status_code=204)
