"""
routers/ai.py – AI chat endpoint with auto-apply of file actions.
"""
from fastapi import APIRouter, HTTPException
from models import ChatRequest, ChatResponse
from services import ai_service, file_service, project_service, build_service

router = APIRouter()


@router.post("/{project_id}/chat", response_model=ChatResponse)
def chat(project_id: str, req: ChatRequest):
    # Validate project exists
    try:
        project = project_service.get_project(project_id)
    except FileNotFoundError as e:
        raise HTTPException(status_code=404, detail=str(e))

    # Load context files
    context: dict[str, str] = {}
    for path in req.context_files:
        try:
            context[path] = file_service.read_file(project_id, path)
        except Exception:
            pass

    # Run AI
    try:
        response = ai_service.run_chat(req.messages, context)
    except Exception as exc:
        raise HTTPException(status_code=502, detail=f"AI provider error: {exc}")

    # Apply actions
    applied_errors: list[str] = []
    for action in response.actions:
        try:
            if action.type == "write_file" and action.path:
                file_service.write_file(project_id, action.path, action.content or "")
            elif action.type == "delete_file" and action.path:
                file_service.delete_file(project_id, action.path)
            elif action.type == "build":
                build_service.run_build(project_id, project.build_command)
            elif action.type == "deploy":
                builds = build_service.list_builds(project_id)
                successful = [b for b in builds if b.status == "success"]
                if successful:
                    build_service.deploy_build(
                        project_id, project.name, project.output_dir, successful[0].id
                    )
        except Exception as exc:
            applied_errors.append(f"[{action.type}] {exc}")

    if applied_errors:
        response.message += "\n\n⚠️ Errors applying actions:\n" + "\n".join(applied_errors)

    return response
