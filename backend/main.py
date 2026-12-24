import token

from fastapi import FastAPI, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy.orm import Session
from fastapi.security import OAuth2PasswordRequestForm
from fastapi.middleware.cors import CORSMiddleware


from backend.database import get_db, create_tables, test_connection
from backend.security import (hash_password, verify_password,create_access_token, get_current_user)
from backend.models import IdeaModel, UserModel, ProjectModel, AnalysisModel, ChatMessageModel, SRSModel, TechStackModel, RoadmapModel, ArchitectureModel, DatabaseSchemaModel,APIDesignModel, GitHubAccountModel, CodeReviewModel
from backend.ai_service import analyze_idea, chat_with_ai, generate_srs, recommend_tech_stack, generate_roadmap, generate_architecture,generate_database_schema, generate_api_design, review_repository_code

import base64
from urllib.parse import quote


import os

from fastapi import Request
from starlette.middleware.sessions import SessionMiddleware

from backend.github_service import (
    oauth,
    encrypt_github_token,
    decrypt_github_token
)


app = FastAPI(
    title="Idea2Project API",
    description="From Idea to Implementation",
    version="1.0.0"
)

@app.on_event("startup")
def startup_event():
    create_tables()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.add_middleware(
    SessionMiddleware,
    secret_key=os.getenv("SESSION_SECRET_KEY"),
    same_site="lax",
    https_only=False
)

@app.get("/")

def home():
    return {
        "message":"Welcome to Idea2Project!",
        "status": "Backend is running successfully"
    }


class Idea(BaseModel):
    title: str
    description: str


@app.post("/ideas", status_code=201)
def create_idea(idea: Idea, db: Session = Depends(get_db)):

    new_idea = IdeaModel( 
        title=idea.title,
        description=idea.description
    )

    db.add(new_idea)
    db.commit()
    db.refresh(new_idea)

    return {
        "message": "Idea received successfully!",
        "id": new_idea.id,
        "title": idea.title,
        "description": idea.description
    }

@app.get("/ideas")
def get_ideas(db: Session = Depends(get_db)):
    ideas = db.query(IdeaModel).all()
    return ideas

@app.get("/ideas/{idea_id}")
def get_idea(idea_id: int, db: Session = Depends(get_db)):

    idea = db.query(IdeaModel).filter(IdeaModel.id == idea_id).first()

    if idea is None:
        raise HTTPException(status_code=404, detail="Idea not found")

    return idea


@app.delete("/ideas/{idea_id}")
def delete_idea(
    idea_id: int,
    db: Session = Depends(get_db)
):
    idea = db.query(IdeaModel).filter(
        IdeaModel.id == idea_id
    ).first()

    if idea is None:
        raise HTTPException(
            status_code=404,
            detail="Idea not found"
        )

    db.delete(idea)
    db.commit()

    return {
        "message": "Idea deleted successfully!",
        "deleted_id": idea_id
    }


@app.put("/ideas/{idea_id}")
def update_idea(
    idea_id: int,
    idea: Idea,
    db: Session = Depends(get_db)
):
    existing_idea = db.query(IdeaModel).filter(
        IdeaModel.id == idea_id
        ).first()

    if existing_idea is None:
        raise HTTPException(
            status_code=404,
            detail="Idea not found"
        )

    existing_idea.title = idea.title
    existing_idea.description = idea.description
    
    db.commit()
    db.refresh(existing_idea)

    return{
        "message": "Idea updated succsessfullly!",
        "id": existing_idea.id,
        "title": existing_idea.title,
        "description": existing_idea.description
    }






class UserCreate(BaseModel):
    name: str
    email: str
    password: str

@app.post("/register", status_code=201)
def register_user(user: UserCreate, db: Session = Depends(get_db)):

    existing_user = db.query(UserModel).filter(
        UserModel.email == user.email).first()

    if existing_user:
        raise HTTPException(
            status_code=409,
            detail="Email already registered"
        )

    hashed_password = hash_password(user.password)

    new_user = UserModel(
        name=user.name,
        email=user.email,
        hashed_password=hashed_password
    )

    db.add(new_user)
    db.commit()
    db.refresh(new_user)

    return{
        "message": "User registered successfully!",
        "id":new_user.id,
        "name": new_user.name,
        "email": new_user.email
    }






class UserLogin(BaseModel):
    email: str
    password:str

@app.post("/login")
def login_user(form_data: OAuth2PasswordRequestForm=Depends(), db: Session = Depends(get_db)):

    existing_user = db.query(UserModel).filter(
        UserModel.email == form_data.username
    ).first()

    if existing_user is None:
        raise HTTPException(
            status_code = 404,
            detail = "User not found"
        )

    if not verify_password(form_data.password, existing_user.hashed_password):
        raise HTTPException(
            status_code=401,
            detail="Invalid Password"
        )

    access_token = create_access_token(
        data={"sub":str(existing_user.id)}
    )

    return{
        "access_token": access_token,
        "token_type": "bearer",
    }


@app.get("/profile")
def get_profile(
    current_user: UserModel = Depends(get_current_user)
):
    return {
        "id": current_user.id,
        "name": current_user.name,
        "email": current_user.email,
    }








class ProjectCreate(BaseModel):
    title: str
    description: str

@app.post("/projects", status_code=201)
def create_project(
    project: ProjectCreate,
    db: Session = Depends(get_db),
    current_user: UserModel = Depends(get_current_user)
):

    new_project = ProjectModel(
        title=project.title,
        description=project.description,
        user_id=current_user.id
    )

    db.add(new_project)
    db.commit()
    db.refresh(new_project)

    return {
        "message": "Project created successfully!",
        "id": new_project.id,
        "title": new_project.title,
        "description": new_project.description,
        "status": new_project.status,
    }

@app.get("/projects")
def get_projects(
    db:Session = Depends(get_db),
    current_user: UserModel = Depends(get_current_user)
):

    projects = db.query(ProjectModel).filter(
        ProjectModel.user_id == current_user.id
    ).all()

    return projects


@app.get("/projects/{project_id}")
def get_project(
    project_id: int,
    db: Session = Depends(get_db),
    current_user: UserModel = Depends(get_current_user)
):
    project = db.query(ProjectModel).filter(
        ProjectModel.id == project_id,
        ProjectModel.user_id == current_user.id
    ).first()

    if project is None:
        raise HTTPException(
            status_code=404,
            detail="Project not found"
        )

    return project






class ProjectUpdate(BaseModel):
    title: str | None = None
    description:str | None = None
    status: str | None = None

@app.put("/projects/{project_id}")
def update_project(
    project_id: int,
    project_data: ProjectUpdate,
    db: Session = Depends(get_db),
    current_user: UserModel = Depends(get_current_user)
):
    project = db.query(ProjectModel).filter(
        ProjectModel.id == project_id,
        ProjectModel.user_id == current_user.id
    ).first()

    if project is None:
        raise HTTPException(
            status_code=404,
            detail="Project not found"
        )

    update_data = project_data.model_dump(exclude_unset=True)

    for key, value in update_data.items():
        setattr(project, key, value)

    db.commit()
    db.refresh(project)

    return {
        "message":"Project updated sccessfully",
        "id": project.id,
        "title": project.title,
        "description":project.description,
        "status": project.status
    }


@app.delete("/projects/{project_id}")
def delete_project(
    project_id: int,
    db: Session = Depends(get_db),
    current_user:UserModel = Depends(get_current_user)
):
    project = db.query(ProjectModel).filter(
        ProjectModel.id == project_id,
        ProjectModel.user_id == current_user.id
    ).first()

    if project is None:
        raise HTTPException(
            status_code=404,
            detail="Project not found"
        )

    db.delete(project)
    db.commit()

    return {
        "message": "Project deleted successfully!"
    }





class IdeaAnalysisRequest(BaseModel):
    idea: str

@app.post("/ai/analyze")
def analyze_project_idea(
    request: IdeaAnalysisRequest,
    db:Session = Depends(get_db),
    current_user: UserModel = Depends(get_current_user)
):

    try:
        result = analyze_idea(request.idea)

        print("1. GEMINI SUCCESS")

        new_analysis = AnalysisModel(
            idea=request.idea,
            analysis=result,
            user_id=current_user.id
        )
        print("2. OBJECT CREATED")

        db.add(new_analysis)
        print("3. DATA ADDED")

        db.commit()
        print("4. DATABASE COMMIT SUCCESS")

        db.refresh(new_analysis)
        print("5. DATABASE REFRESH SUCCESS")

        return {
                "message": "Idea analyzed successfully",
                "analysis_id": new_analysis.id,
                "analysis": new_analysis.analysis
            }

    except Exception as e:
        db.rollback()

        print("GEMINI API ERROR:", repr(e))

        raise HTTPException(
            status_code=503,
            detail="AI service is temporarily unavailable. Please try again."
        )

# @app.post("/test-analysis-save")
# def test_analysis_save(
#     db: Session = Depends(get_db),
#     current_user: UserModel = Depends(get_current_user)
# ):
#     try:
#         new_analysis = AnalysisModel(
#             idea="Test project idea",
#             analysis="This is a database test.",
#             user_id=current_user.id
#         )

#         db.add(new_analysis)
#         db.commit()
#         db.refresh(new_analysis)

#         return {
#             "message": "Database save successful",
#             "id": new_analysis.id
#         }

#     except Exception as e:
#         db.rollback()
#         print("DATABASE ERROR:", repr(e))
#         raise HTTPException(status_code=500, detail="Database save failed")


@app.get("/ai/analyses")
def get_saved_analyses(
    db:Session= Depends(get_db),
    current_user:UserModel = Depends(get_current_user)
):
    analyses = db.query(AnalysisModel).filter(
        AnalysisModel.user_id == current_user.id
    ).order_by(
        AnalysisModel.created_at.desc()
    ).all()

    return analyses


@app.get("/ai/analyses/{analysis_id}")
def get_analysis_by_id(
    analysis_id:int,
    db: Session = Depends(get_db),
    current_user:UserModel = Depends(get_current_user)
):
    analysis = db.query(AnalysisModel).filter(
        AnalysisModel.id == analysis_id,
        AnalysisModel.user_id == current_user.id
    ).first()

    if not analysis:
        raise HTTPException(
            status_code=404,
            detail="Analysis not found"
        )

    return analysis


@app.delete("/ai/analyses/{analysis_id}")
def delete_analysis(
    analysis_id: int,
    db: Session = Depends(get_db),
    current_user: UserModel = Depends(get_current_user)
):
    analysis = db.query(AnalysisModel).filter(
        AnalysisModel.id == analysis_id,
        AnalysisModel.user_id == current_user.id
    ).first()

    if not analysis:
        raise HTTPException(
            status_code=404,
            detail="Analysis not found"
        )

    db.delete(analysis)
    db.commit()

    return {
        "message" : "Analysis deleted successfully"
    }








class AnalysisUpdate(BaseModel):
    idea: str | None = None
    analysis: str | None = None

@app.patch("/ai/analyses/{analysis_id}")
def update_analysis(
    analysis_id: int,
    request: AnalysisUpdate,
    db: Session = Depends(get_db),
    current_user: UserModel = Depends(get_current_user)
):

    analysis = db.query(AnalysisModel).filter(
        AnalysisModel.id == analysis_id,
        AnalysisModel.user_id == current_user.id
    ).first()

    if not analysis:
        raise HTTPException(
            status_code=404,
            detail="Analysis not found"
        )

    update_data = request.model_dump(exclude_unset=True)

    if not update_data:
        raise HTTPException(
            status_code=400,
            detail="No fields provided for update"
        )

    for key, value in update_data.items():
        setattr(analysis, key, value)

    db.commit()
    db.refresh(analysis)

    return {
        "message": "Analysis updated successfully",
        "analysis": analysis
    }



# Chatbot request schema

class ChatRequest(BaseModel):
    question: str


# AI Chatbot endpoint
@app.post("/ai/chat")
def ai_chat(
    request: ChatRequest,
    db: Session = Depends(get_db),
    current_user: UserModel = Depends(get_current_user)
):

    try:
        history = db.query(ChatMessageModel).filter(
            ChatMessageModel.user_id == current_user.id
        ).order_by(
            ChatMessageModel.created_at.asc()
        ).all()

        response = chat_with_ai(request.question,history)

        new_chat = ChatMessageModel(
            question=request.question,
            answer=response,
            user_id=current_user.id
        )

        db.add(new_chat)
        db.commit()
        db.refresh(new_chat)

        return {
            "message" : "AI response generated seccessfully!",
            "chat_id" : new_chat.id,
            "question": new_chat.question,
            "answer": new_chat.answer
        }

    except Exception as e:
        db.rollback()
        print("CHATBOT ERROR:", repr(e))

        raise HTTPException(
            status_code = 503,
            detail="AI sevices is temporarily unavailable"
        )


@app.get("/ai/chats")
def get_chat_history(
    db: Session = Depends(get_db),
    current_user: UserModel = Depends(get_current_user)
):
    chats = db.query(ChatMessageModel).filter(
        ChatMessageModel.user_id == current_user.id
    ).order_by(
        ChatMessageModel.created_at.desc()
    ).all()

    return chats




@app.get("/ai/chats/{chat_id}")
def get_chat_by_id(
    chat_id: int,
    db: Session = Depends(get_db),
    current_user: UserModel = Depends(get_current_user)
):
    chat = db.query(ChatMessageModel).filter(
        ChatMessageModel.id == chat_id,
        ChatMessageModel.user_id == current_user.id
    ).first()

    if not chat:
        raise HTTPException(
            status_code=404,
            detail="Chat not found"
        )

    return chat



@app.delete("/ai/chats/{chat_id}")
def delete_chat(
    chat_id:int,
    db:Session = Depends(get_db),
    current_user: UserModel = Depends(get_current_user)
):
    chat = db.query(ChatMessageModel).filter(
        ChatMessageModel.id == chat_id,
        ChatMessageModel.user_id == current_user.id
    ).first()

    if not chat:
        raise HTTPException(
            status_code = 404,
            detail="Chat not found"
        )

    db.delete(chat)
    db.commit()

    return {
        "message" : "Chat deleted successfully"
    }


@app.delete("/ai/chats")
def clear_chat_history(
    db: Session = Depends(get_db),
    current_user: UserModel = Depends(get_current_user)
):
    deleted_count = db.query(ChatMessageModel).filter(
        ChatMessageModel.user_id == current_user.id
    ).delete(synchronize_session=False)

    db.commit()

    return {
        "message" : "Chat history cleared successfully",
        "deleted_chats": deleted_count
    }






class SRSRequest(BaseModel):
    idea: str

@app.post("/ai/generate-srs")
def create_srs(
    request: SRSRequest,
    db: Session =Depends(get_db),
    current_user: UserModel = Depends(get_current_user)
):
    try:
        srs_content = generate_srs(request.idea)

        new_srs = SRSModel(
            idea=request.idea,
            srs_content=srs_content,
            user_id=current_user.id
        )
        db.add(new_srs)
        db.commit()
        db.refresh(new_srs)

        return {
            "message": "SRS generated successfully",
            "srs_id": new_srs.id,
            "idea": new_srs.idea,
            "srs_content": new_srs.srs_content
        }

    except Exception as e:
        db.rollback()
        print("SRS ERROR:", repr(e))
        raise HTTPException(
            status_code=503,
            detail="SRS generation failed"
        )


@app.get("/ai/srs")
def get_all_srs(
    db: Session= Depends(get_db),
    current_user: UserModel = Depends(get_current_user)
):

    srs_list = db.query(SRSModel).filter(
        SRSModel.user_id == current_user.id
    ).order_by(
        SRSModel.created_at.desc()
    ).all()

    return srs_list


@app.get("/ai/srs/{srs_id}")
def get_srs_by_id(
    srs_id: int,
    db: Session = Depends(get_db),
    current_user: UserModel = Depends(get_current_user)
):
    srs = db.query(SRSModel).filter(
        SRSModel.id == srs_id,
        SRSModel.user_id == current_user.id
    ).first()

    if not srs:
        raise HTTPException(
            status_code=404,
            detail="SRS not found"
        )

    return srs



class SRSUpdate(BaseModel):
    idea: str | None = None
    srs_content: str | None = None


@app.patch("/ai/srs/{srs_id}")
def update_srs(
    srs_id: int,
    request: SRSUpdate,
    db: Session = Depends(get_db),
    current_user: UserModel = Depends(get_current_user)
):
    srs = db.query(SRSModel).filter(
        SRSModel.id == srs_id,
        SRSModel.user_id == current_user.id
    ).first()

    if not srs:
        raise HTTPException(
            status_code=404,
            detail="SRS not found"
        )

    update_data = request.model_dump(exclude_unset=True)

    for key, value in update_data.items():
        setattr(srs, key, value)

    db.commit()
    db.refresh(srs)

    return {
        "message": "SRS updated successfully",
        "srs": srs
    }


@app.delete("/ai/srs/{srs_id}")
def delete_srs(
    srs_id: int,
    db: Session = Depends(get_db),
    current_user: UserModel = Depends(get_current_user)
):
    srs = db.query(SRSModel).filter(
        SRSModel.id == srs_id,
        SRSModel.user_id == current_user.id
    ).first()

    if not srs:
        raise HTTPException(
            status_code=404,
            detail="SRS not found"
        )

    db.delete(srs)
    db.commit()

    return {
        "message": "SRS deleted successfully"
    }



@app.delete("/ai/srs")
def delete_all_srs(
    db: Session = Depends(get_db),
    current_user: UserModel = Depends(get_current_user)
):
    deleted_count = db.query(SRSModel).filter(
        SRSModel.user_id == current_user.id
    ).delete(synchronize_session=False)

    db.commit()

    return {
        "message": "All SRS documents deleted successfully",
        "deleted_count": deleted_count
    }



class TechStackRequest(BaseModel):
    idea: str


@app.post("/ai/recommend-tech-stack")
def create_tech_stack(
    request: TechStackRequest,
    db: Session = Depends(get_db),
    current_user: UserModel = Depends(get_current_user)
):
    try:
        recommendations = recommend_tech_stack(request.idea)

        new_stack = TechStackModel(
            idea=request.idea,
            recommendations=recommendations,
            user_id=current_user.id
        )

        db.add(new_stack)
        db.commit()
        db.refresh(new_stack)

        return {
            "message": "Tech stack generated successfully",
            "stack_id": new_stack.id,
            "idea": new_stack.idea,
            "recommendations": new_stack.recommendations
        }

    except Exception as e:
        db.rollback()
        print("TECH STACK ERROR:", repr(e))
        raise HTTPException(
            status_code=503,
            detail="Tech stack generation failed"
        )


@app.get("/ai/tech-stacks")
def get_all_tech_stacks(
    db: Session = Depends(get_db),
    current_user: UserModel = Depends(get_current_user)
):
    stacks = db.query(TechStackModel).filter(
        TechStackModel.user_id == current_user.id
    ).order_by(
        TechStackModel.created_at.desc()
    ).all()

    return stacks



@app.get("/ai/tech-stacks/{stack_id}")
def get_tech_stack_by_id(
    stack_id: int,
    db: Session = Depends(get_db),
    current_user: UserModel = Depends(get_current_user)
):
    stack = db.query(TechStackModel).filter(
        TechStackModel.id == stack_id,
        TechStackModel.user_id == current_user.id
    ).first()

    if not stack:
        raise HTTPException(
            status_code=404,
            detail="Tech stack not found"
        )

    return stack


class TechStackUpdate(BaseModel):
    idea: str | None = None
    recommendations: str | None = None


@app.patch("/ai/tech-stacks/{stack_id}")
def update_tech_stack(
    stack_id: int,
    request: TechStackUpdate,
    db: Session = Depends(get_db),
    current_user: UserModel = Depends(get_current_user)
):
    stack = db.query(TechStackModel).filter(
        TechStackModel.id == stack_id,
        TechStackModel.user_id == current_user.id
    ).first()

    if not stack:
        raise HTTPException(
            status_code=404,
            detail="Tech stack not found"
        )

    update_data = request.model_dump(exclude_unset=True)

    for key, value in update_data.items():
        setattr(stack, key, value)

    db.commit()
    db.refresh(stack)

    return {
        "message": "Tech stack updated successfully",
        "tech_stack": stack
    }


@app.delete("/ai/tech-stacks/{stack_id}")
def delete_tech_stack(
    stack_id: int,
    db: Session = Depends(get_db),
    current_user: UserModel = Depends(get_current_user)
):
    stack = db.query(TechStackModel).filter(
        TechStackModel.id == stack_id,
        TechStackModel.user_id == current_user.id
    ).first()

    if not stack:
        raise HTTPException(
            status_code=404,
            detail="Tech stack not found"
        )

    db.delete(stack)
    db.commit()

    return {
        "message": "Tech stack deleted successfully"
    }



@app.delete("/ai/tech-stacks")
def delete_all_tech_stacks(
    db: Session = Depends(get_db),
    current_user: UserModel = Depends(get_current_user)
):
    deleted_count = db.query(TechStackModel).filter(
        TechStackModel.user_id == current_user.id
    ).delete(synchronize_session=False)

    db.commit()

    return {
        "message": "All tech stacks deleted successfully",
        "deleted_count": deleted_count
    }




class RoadmapRequest(BaseModel):
    idea: str


@app.post("/ai/generate-roadmap")
def create_roadmap(
    request: RoadmapRequest,
    db: Session = Depends(get_db),
    current_user: UserModel = Depends(get_current_user)
):
    try:
        roadmap_content = generate_roadmap(request.idea)

        new_roadmap = RoadmapModel(
            idea=request.idea,
            roadmap=roadmap_content,
            user_id=current_user.id
        )

        db.add(new_roadmap)
        db.commit()
        db.refresh(new_roadmap)

        return {
            "message": "Roadmap generated successfully",
            "roadmap_id": new_roadmap.id,
            "idea": new_roadmap.idea,
            "roadmap": new_roadmap.roadmap
        }

    except Exception as e:
        db.rollback()
        print("ROADMAP ERROR:", repr(e))
        raise HTTPException(
            status_code=503,
            detail="Roadmap generation failed"
        )

@app.get("/ai/roadmaps")
def get_all_roadmaps(
    db: Session = Depends(get_db),
    current_user: UserModel = Depends(get_current_user)
):
    roadmaps = db.query(RoadmapModel).filter(
        RoadmapModel.user_id == current_user.id
    ).order_by(
        RoadmapModel.created_at.desc()
    ).all()

    return roadmaps


@app.get("/ai/roadmaps/{roadmap_id}")
def get_roadmap(
    roadmap_id: int,
    db: Session = Depends(get_db),
    current_user: UserModel = Depends(get_current_user)
):
    roadmap = db.query(RoadmapModel).filter(
        RoadmapModel.id == roadmap_id,
        RoadmapModel.user_id == current_user.id
    ).first()

    if not roadmap:
        raise HTTPException(
            status_code=404,
            detail="Roadmap not found"
        )

    return roadmap




class RoadmapUpdate(BaseModel):
    idea: str | None = None
    roadmap: str | None = None


@app.patch("/ai/roadmaps/{roadmap_id}")
def update_roadmap(
    roadmap_id: int,
    request: RoadmapUpdate,
    db: Session = Depends(get_db),
    current_user: UserModel = Depends(get_current_user)
):
    roadmap = db.query(RoadmapModel).filter(
        RoadmapModel.id == roadmap_id,
        RoadmapModel.user_id == current_user.id
    ).first()

    if not roadmap:
        raise HTTPException(
            status_code=404,
            detail="Roadmap not found"
        )

    update_data = request.model_dump(exclude_unset=True)

    for key, value in update_data.items():
        setattr(roadmap, key, value)

    db.commit()
    db.refresh(roadmap)

    return {
        "message": "Roadmap updated successfully",
        "roadmap": roadmap
    }


@app.delete("/ai/roadmaps/{roadmap_id}")
def delete_roadmap(
    roadmap_id: int,
    db: Session = Depends(get_db),
    current_user: UserModel = Depends(get_current_user)
):
    roadmap = db.query(RoadmapModel).filter(
        RoadmapModel.id == roadmap_id,
        RoadmapModel.user_id == current_user.id
    ).first()

    if not roadmap:
        raise HTTPException(
            status_code=404,
            detail="Roadmap not found"
        )

    db.delete(roadmap)
    db.commit()

    return {
        "message": "Roadmap deleted successfully"
    }



@app.delete("/ai/roadmaps")
def delete_all_roadmaps(
    db: Session = Depends(get_db),
    current_user: UserModel = Depends(get_current_user)
):
    deleted_count = db.query(RoadmapModel).filter(
        RoadmapModel.user_id == current_user.id
    ).delete(synchronize_session=False)

    db.commit()

    return {
        "message": "All roadmaps deleted successfully",
        "deleted_count": deleted_count
    }



class ArchitectureRequest(BaseModel):
    idea: str


@app.post("/ai/generate-architecture")
def create_architecture(
    request: ArchitectureRequest,
    db: Session = Depends(get_db),
    current_user: UserModel = Depends(get_current_user)
):
    try:
        result = generate_architecture(request.idea)

        new_architecture = ArchitectureModel(
            idea=request.idea,
            architecture=result,
            user_id=current_user.id
        )

        db.add(new_architecture)
        db.commit()
        db.refresh(new_architecture)

        return {
            "message": "System architecture generated successfully",
            "architecture_id": new_architecture.id,
            "idea": new_architecture.idea,
            "architecture": new_architecture.architecture
        }

    except Exception as e:
        db.rollback()
        print("ARCHITECTURE ERROR:", repr(e))
        raise HTTPException(
            status_code=503,
            detail="Unable to generate system architecture. Please try again."
        )




@app.get("/ai/architectures")
def get_architectures(
    db: Session = Depends(get_db),
    current_user: UserModel = Depends(get_current_user)
):
    architectures = db.query(ArchitectureModel).filter(
        ArchitectureModel.user_id == current_user.id
    ).order_by(
        ArchitectureModel.created_at.desc()
    ).all()

    return architectures



@app.get("/ai/architectures/{architecture_id}")
def get_architecture(
    architecture_id: int,
    db: Session = Depends(get_db),
    current_user: UserModel = Depends(get_current_user)
):
    architecture = db.query(ArchitectureModel).filter(
        ArchitectureModel.id == architecture_id,
        ArchitectureModel.user_id == current_user.id
    ).first()

    if not architecture:
        raise HTTPException(
            status_code=404,
            detail="Architecture not found"
        )

    return architecture


class ArchitectureUpdate(BaseModel):
    idea: str | None = None
    architecture: str | None = None


@app.patch("/ai/architectures/{architecture_id}")
def update_architecture(
    architecture_id: int,
    request: ArchitectureUpdate,
    db: Session = Depends(get_db),
    current_user: UserModel = Depends(get_current_user)
):
    architecture = db.query(ArchitectureModel).filter(
        ArchitectureModel.id == architecture_id,
        ArchitectureModel.user_id == current_user.id
    ).first()

    if not architecture:
        raise HTTPException(
            status_code=404,
            detail="Architecture not found"
        )

    update_data = request.model_dump(exclude_unset=True)

    for key, value in update_data.items():
        setattr(architecture, key, value)

    db.commit()
    db.refresh(architecture)

    return {
        "message": "Architecture updated successfully",
        "architecture": architecture
    }



@app.delete("/ai/architectures/{architecture_id}")
def delete_architecture(
    architecture_id: int,
    db: Session = Depends(get_db),
    current_user: UserModel = Depends(get_current_user)
):
    architecture = db.query(ArchitectureModel).filter(
        ArchitectureModel.id == architecture_id,
        ArchitectureModel.user_id == current_user.id
    ).first()

    if not architecture:
        raise HTTPException(
            status_code=404,
            detail="Architecture not found"
        )

    db.delete(architecture)
    db.commit()

    return {
        "message": "Architecture deleted successfully"
    }




@app.delete("/ai/architectures")
def delete_all_architectures(
    db: Session = Depends(get_db),
    current_user: UserModel = Depends(get_current_user)
):
    db.query(ArchitectureModel).filter(
        ArchitectureModel.user_id == current_user.id
    ).delete(synchronize_session=False)

    db.commit()

    return {
        "message": "All architectures deleted successfully"
    }



class DatabaseSchemaRequest(BaseModel):
    idea: str



@app.post("/ai/generate-database-schema")
def create_database_schema(
    request: DatabaseSchemaRequest,
    db: Session = Depends(get_db),
    current_user: UserModel = Depends(get_current_user)
):
    try:
        result = generate_database_schema(request.idea)

        new_schema = DatabaseSchemaModel(
            idea=request.idea,
            schema_content=result,
            user_id=current_user.id
        )

        db.add(new_schema)
        db.commit()
        db.refresh(new_schema)

        return {
            "message": "Database schema generated successfully",
            "schema_id": new_schema.id,
            "idea": new_schema.idea,
            "schema_content": new_schema.schema_content
        }

    except Exception as e:
        db.rollback()
        print("DATABASE SCHEMA ERROR:", repr(e))
        raise HTTPException(
            status_code=503,
            detail="Database schema generation failed"
        )



@app.get("/ai/database-schemas")
def get_database_schemas(
    db: Session = Depends(get_db),
    current_user: UserModel = Depends(get_current_user)
):
    schemas = db.query(DatabaseSchemaModel).filter(
        DatabaseSchemaModel.user_id == current_user.id
    ).order_by(DatabaseSchemaModel.created_at.desc()).all()

    return schemas



@app.get("/ai/database-schemas/{schema_id}")
def get_database_schema(
    schema_id: int,
    db: Session = Depends(get_db),
    current_user: UserModel = Depends(get_current_user)
):
    schema = db.query(DatabaseSchemaModel).filter(
        DatabaseSchemaModel.id == schema_id,
        DatabaseSchemaModel.user_id == current_user.id
    ).first()

    if not schema:
        raise HTTPException(status_code=404, detail="Database schema not found")

    return schema




class DatabaseSchemaUpdate(BaseModel):
    idea: str | None = None
    schema_content: str | None = None


@app.patch("/ai/database-schemas/{schema_id}")
def update_database_schema(
    schema_id: int,
    request: DatabaseSchemaUpdate,
    db: Session = Depends(get_db),
    current_user: UserModel = Depends(get_current_user)
):
    schema = db.query(DatabaseSchemaModel).filter(
        DatabaseSchemaModel.id == schema_id,
        DatabaseSchemaModel.user_id == current_user.id
    ).first()

    if not schema:
        raise HTTPException(status_code=404, detail="Database schema not found")

    update_data = request.model_dump(exclude_unset=True)

    for key, value in update_data.items():
        setattr(schema, key, value)

    db.commit()
    db.refresh(schema)

    return {
        "message": "Database schema updated successfully",
        "database_schema": schema
    }




@app.delete("/ai/database-schemas/{schema_id}")
def delete_database_schema(
    schema_id: int,
    db: Session = Depends(get_db),
    current_user: UserModel = Depends(get_current_user)
):
    schema = db.query(DatabaseSchemaModel).filter(
        DatabaseSchemaModel.id == schema_id,
        DatabaseSchemaModel.user_id == current_user.id
    ).first()

    if not schema:
        raise HTTPException(status_code=404, detail="Database schema not found")

    db.delete(schema)
    db.commit()

    return {"message": "Database schema deleted successfully"}


@app.delete("/ai/database-schemas")
def delete_all_database_schemas(
    db: Session = Depends(get_db),
    current_user: UserModel = Depends(get_current_user)
):
    db.query(DatabaseSchemaModel).filter(
        DatabaseSchemaModel.user_id == current_user.id
    ).delete(synchronize_session=False)

    db.commit()

    return {"message": "All database schemas deleted successfully"}




class APIDesignRequest(BaseModel):
    idea: str


@app.post("/ai/generate-api-design")
def create_api_design(
    request: APIDesignRequest,
    db: Session = Depends(get_db),
    current_user: UserModel = Depends(get_current_user)
):
    try:
        result = generate_api_design(request.idea)

        new_design = APIDesignModel(
            idea=request.idea,
            api_design=result,
            user_id=current_user.id
        )

        db.add(new_design)
        db.commit()
        db.refresh(new_design)

        return {
            "message": "API design generated successfully",
            "api_design_id": new_design.id,
            "idea": new_design.idea,
            "api_design": new_design.api_design
        }

    except Exception as e:
        db.rollback()
        print("API DESIGN ERROR:", repr(e))
        raise HTTPException(
            status_code=503,
            detail="API design generation failed"
        )


@app.get("/ai/api-designs")
def get_api_designs(
    db: Session = Depends(get_db),
    current_user: UserModel = Depends(get_current_user)
):
    designs = db.query(APIDesignModel).filter(
        APIDesignModel.user_id == current_user.id
    ).order_by(
        APIDesignModel.created_at.desc()
    ).all()

    return designs


@app.get("/ai/api-designs/{design_id}")
def get_api_design(
    design_id: int,
    db: Session = Depends(get_db),
    current_user: UserModel = Depends(get_current_user)
):
    design = db.query(APIDesignModel).filter(
        APIDesignModel.id == design_id,
        APIDesignModel.user_id == current_user.id
    ).first()

    if not design:
        raise HTTPException(
            status_code=404,
            detail="API design not found"
        )

    return design


class APIDesignUpdate(BaseModel):
    idea: str | None = None
    api_design: str | None = None


@app.patch("/ai/api-designs/{design_id}")
def update_api_design(
    design_id: int,
    request: APIDesignUpdate,
    db: Session = Depends(get_db),
    current_user: UserModel = Depends(get_current_user)
):
    design = db.query(APIDesignModel).filter(
        APIDesignModel.id == design_id,
        APIDesignModel.user_id == current_user.id
    ).first()

    if not design:
        raise HTTPException(
            status_code=404,
            detail="API design not found"
        )

    update_data = request.model_dump(exclude_unset=True)

    for key, value in update_data.items():
        setattr(design, key, value)

    db.commit()
    db.refresh(design)

    return {
        "message": "API design updated successfully",
        "api_design": design
    }


@app.delete("/ai/api-designs/{design_id}")
def delete_api_design(
    design_id: int,
    db: Session = Depends(get_db),
    current_user: UserModel = Depends(get_current_user)
):
    design = db.query(APIDesignModel).filter(
        APIDesignModel.id == design_id,
        APIDesignModel.user_id == current_user.id
    ).first()

    if not design:
        raise HTTPException(
            status_code=404,
            detail="API design not found"
        )

    db.delete(design)
    db.commit()

    return {
        "message": "API design deleted successfully"
    }



@app.delete("/ai/api-designs")
def delete_all_api_designs(
    db: Session = Depends(get_db),
    current_user: UserModel = Depends(get_current_user)
):
    db.query(APIDesignModel).filter(
        APIDesignModel.user_id == current_user.id
    ).delete(synchronize_session=False)

    db.commit()

    return {
        "message": "All API designs deleted successfully"
    }





@app.get("/github/connect")
async def connect_github(
    request: Request,
    current_user: UserModel = Depends(get_current_user)
):
    # Remember which Idea2Project user is connecting GitHub
    request.session["idea2project_user_id"] = current_user.id

    redirect_uri = os.getenv("GITHUB_REDIRECT_URI")

    # Generate GitHub authorization redirect
    redirect_response = await oauth.github.authorize_redirect(
        request,
        redirect_uri
    )

    # Extract GitHub authorization URL
    authorization_url = redirect_response.headers.get("location")

    return {
        "authorization_url": authorization_url
    }



@app.get("/github/callback")
async def github_callback(
    request: Request,
    db: Session = Depends(get_db)
):
    try:
        # Authlib verifies OAuth state and exchanges code for token
        token = await oauth.github.authorize_access_token(request)

        # Get the Idea2Project user who started this connection
        user_id = request.session.pop("idea2project_user_id", None)

        if user_id is None:
            raise HTTPException(
                status_code=400,
                detail="Login session expired. Connect GitHub again."
            )

        current_user = db.query(UserModel).filter(
            UserModel.id == user_id
        ).first()

        if not current_user:
            raise HTTPException(
                status_code=404,
                detail="Idea2Project user not found"
            )

        # Fetch GitHub profile
        github_response = await oauth.github.get(
            "user",
            token=token
        )

        github_response.raise_for_status()
        github_user = github_response.json()

        # Check existing GitHub account
        existing_account = db.query(GitHubAccountModel).filter(
            GitHubAccountModel.user_id == current_user.id
        ).first()

        account_by_github_id = db.query(GitHubAccountModel).filter(
            GitHubAccountModel.github_user_id == str(github_user["id"])
        ).first()

        if account_by_github_id and account_by_github_id.user_id != current_user.id:
            raise HTTPException(
                status_code=409,
                detail="This GitHub account is connected to another user"
            )

        encrypted_token = encrypt_github_token(token["access_token"])

        if existing_account:
            existing_account.github_user_id = str(github_user["id"])
            existing_account.username = github_user["login"]
            existing_account.access_token = encrypted_token
            account = existing_account

        else:
            account = GitHubAccountModel(
                github_user_id=str(github_user["id"]),
                username=github_user["login"],
                access_token=encrypted_token,
                user_id=current_user.id
            )

            db.add(account)

        db.commit()
        db.refresh(account)

        return {
            "message": "GitHub account connected successfully",
            "username": account.username
        }

    except HTTPException:
        db.rollback()
        raise

    except Exception as e:
        db.rollback()
        print("GITHUB CALLBACK ERROR:", repr(e))

        raise HTTPException(
            status_code=503,
            detail="GitHub connection failed"
        )



@app.get("/github/profile")
async def github_profile(
    db: Session = Depends(get_db),
    current_user: UserModel = Depends(get_current_user)
):
    account = db.query(GitHubAccountModel).filter(
        GitHubAccountModel.user_id == current_user.id
    ).first()

    if not account:
        raise HTTPException(
            status_code=404,
            detail="GitHub account not connected"
        )

    token = decrypt_github_token(account.access_token)

    print("TOKEN EXISTS:", bool(token))
    print("TOKEN LENGTH:", len(token) if token else 0)

    github_response = await oauth.github.get(
        "user",
        token={"access_token": token}
    )

    github_response.raise_for_status()
    profile = github_response.json()

    return {
        "username": profile["login"],
        "name": profile.get("name"),
        "avatar_url": profile["avatar_url"],
        "profile_url": profile["html_url"]
    }


@app.get("/github/repositories")
async def github_repositories(
    db: Session = Depends(get_db),
    current_user: UserModel = Depends(get_current_user)
):
    account = db.query(GitHubAccountModel).filter(
        GitHubAccountModel.user_id == current_user.id
    ).first()

    if not account:
        raise HTTPException(
            status_code=404,
            detail="GitHub account not connected"
        )

    token = decrypt_github_token(account.access_token)

    github_response = await oauth.github.get(
        "user/repos",
        token={"access_token": token},
        params={
            "per_page": 100,
            "sort": "updated"
        }
    )

    github_response.raise_for_status()
    repositories = github_response.json()

    return [
        {
            "id": repo["id"],
            "name": repo["name"],
            "full_name": repo["full_name"],
            "private": repo["private"],
            "html_url": repo["html_url"],
            "default_branch": repo["default_branch"]
        }
        for repo in repositories
    ]



@app.get("/github/repositories/{owner}/{repo}/tree")
async def github_repository_tree(
    owner: str,
    repo: str,
    db: Session = Depends(get_db),
    current_user: UserModel = Depends(get_current_user)
):
    # 1. Find connected GitHub account
    account = db.query(GitHubAccountModel).filter(
        GitHubAccountModel.user_id == current_user.id
    ).first()

    if not account:
        raise HTTPException(
            status_code=404,
            detail="GitHub account not connected"
        )

    # 2. Decrypt GitHub access token
    token = decrypt_github_token(account.access_token)

    # 3. Get repository information
    repo_response = await oauth.github.get(
        f"repos/{owner}/{repo}",
        token={"access_token": token}
    )

    repo_response.raise_for_status()
    repo_data = repo_response.json()

    # 4. Get default branch
    default_branch = repo_data["default_branch"]

    # 5. Fetch complete repository file tree
    tree_response = await oauth.github.get(
        f"repos/{owner}/{repo}/git/trees/{default_branch}",
        token={"access_token": token},
        params={"recursive": "1"}
    )

    tree_response.raise_for_status()
    tree_data = tree_response.json()

    # 6. Return only files, not folders
    files = [
        {
            "path": item["path"],
            "type": item["type"],
            "size": item.get("size", 0),
            "sha": item["sha"]
        }
        for item in tree_data["tree"]
        if item["type"] == "blob"
    ]

    return {
        "repository": f"{owner}/{repo}",
        "default_branch": default_branch,
        "total_files": len(files),
        "truncated": tree_data.get("truncated", False),
        "files": files
    }



import base64

@app.get("/github/repositories/{owner}/{repo}/file")
async def github_repository_file(
    owner: str,
    repo: str,
    path: str,
    db: Session = Depends(get_db),
    current_user: UserModel = Depends(get_current_user)
):
    account = db.query(GitHubAccountModel).filter(
        GitHubAccountModel.user_id == current_user.id
    ).first()

    if not account:
        raise HTTPException(
            status_code=404,
            detail="GitHub account not connected"
        )

    token = decrypt_github_token(account.access_token)

    response = await oauth.github.get(
        f"repos/{owner}/{repo}/contents/{path}",
        token={"access_token": token}
    )

    response.raise_for_status()
    file_data = response.json()

    if file_data.get("type") != "file":
        raise HTTPException(
            status_code=400,
            detail="Selected path is not a file"
        )

    content = base64.b64decode(
        file_data["content"]
    ).decode("utf-8")

    return {
        "repository": f"{owner}/{repo}",
        "file_path": path,
        "content": content
    }




@app.post("/github/repositories/{owner}/{repo}/review")
async def review_github_repository(
    owner: str,
    repo: str,
    db: Session = Depends(get_db),
    current_user: UserModel = Depends(get_current_user)
):
    # 1. Check GitHub account connection
    account = db.query(GitHubAccountModel).filter(
        GitHubAccountModel.user_id == current_user.id
    ).first()

    if not account:
        raise HTTPException(
            status_code=404,
            detail="GitHub account not connected"
        )

    # 2. Decrypt GitHub access token
    token = decrypt_github_token(account.access_token)

    # 3. Get repository information
    repo_response = await oauth.github.get(
        f"repos/{owner}/{repo}",
        token={"access_token": token}
    )
    repo_response.raise_for_status()

    repo_data = repo_response.json()
    branch = repo_data["default_branch"]

    # 4. Get complete repository file tree
    tree_response = await oauth.github.get(
        f"repos/{owner}/{repo}/git/trees/{quote(branch, safe='')}",
        token={"access_token": token},
        params={"recursive": "1"}
    )
    tree_response.raise_for_status()

    tree_data = tree_response.json()

    if tree_data.get("truncated"):
        raise HTTPException(
            status_code=400,
            detail="Repository file tree is too large or truncated"
        )

    # 5. Supported file extensions
    allowed_extensions = (
        ".py", ".js", ".ts", ".jsx", ".tsx",
        ".html", ".css", ".json", ".java",
        ".c", ".cpp", ".go", ".php", ".md"
    )

    blocked_names = {
        ".env",
        ".env.local",
        ".env.production",
        "secrets.json",
        "credentials.json"
    }

    selected_files = []
    skipped_files = []
    failed_files = []

    # 6. Filter repository files
    for item in tree_data["tree"]:

        if item["type"] != "blob":
            continue

        path = item["path"]
        filename = path.split("/")[-1].lower()

        if filename in blocked_names:
            skipped_files.append({
                "path": path,
                "reason": "Sensitive file"
            })
            continue

        if not path.lower().endswith(allowed_extensions):
            skipped_files.append({
                "path": path,
                "reason": "Unsupported file type"
            })
            continue

        if item.get("size", 0) > 50000:
            skipped_files.append({
                "path": path,
                "reason": "File exceeds 50 KB"
            })
            continue

        selected_files.append(item)

    # 7. Fetch selected file contents
    files = []

    for item in selected_files:

        path = item["path"]

        try:
            file_response = await oauth.github.get(
                f"repos/{owner}/{repo}/contents/{quote(path, safe='/')}",
                token={"access_token": token},
                params={"ref": branch}
            )

            file_response.raise_for_status()
            file_data = file_response.json()

            if file_data.get("encoding") != "base64":
                skipped_files.append({
                    "path": path,
                    "reason": "Unsupported encoding"
                })
                continue

            content = base64.b64decode(
                file_data["content"]
            ).decode("utf-8", errors="replace")

            files.append({
                "path": path,
                "content": content
            })

        except Exception:
            failed_files.append({
                "path": path,
                "reason": "Unable to fetch file"
            })

    # 8. Check if files are available
    if not files:
        raise HTTPException(
            status_code=400,
            detail="No supported files available for review"
        )

        # 9. Send files to Gemini for batch review
    review = review_repository_code(
        repository_name=f"{owner}/{repo}",
        files=files
    )

    # 10. Check consolidated report
    if not review.get("consolidated_report"):
        raise HTTPException(
            status_code=502,
            detail="AI review report could not be generated"
        )

    # 11. Save review report in PostgreSQL
    try:
        saved_review = CodeReviewModel(
            repository_name=f"{owner}/{repo}",
            total_files=len(files),
            total_batches=review["total_batches"],
            successful_batches=review["successful_batches"],
            report=review["consolidated_report"],
            user_id=current_user.id
        )

        db.add(saved_review)
        db.commit()
        db.refresh(saved_review)

    except Exception as e:
        db.rollback()
        print("CODE REVIEW SAVE ERROR:", repr(e))

        raise HTTPException(
            status_code=500,
            detail="Unable to save code review report"
        )

    # 12. Return review report
    return {
        "review_id": saved_review.id,
        "repository": f"{owner}/{repo}",
        "total_selected_files": len(selected_files),
        "reviewed_files": len(files),
        "skipped_files": skipped_files,
        "failed_files": failed_files,
        "review": review,
        "saved_to_database": True
    }



# Get all saved code review reports
@app.get("/github/reviews")
def get_code_review_history(
    db: Session = Depends(get_db),
    current_user: UserModel = Depends(get_current_user)
):
    reviews = db.query(CodeReviewModel).filter(
        CodeReviewModel.user_id == current_user.id
    ).order_by(
        CodeReviewModel.created_at.desc()
    ).all()

    return {
        "total_reviews": len(reviews),
        "reviews": [
            {
                "review_id": review.id,
                "repository_name": review.repository_name,
                "total_files": review.total_files,
                "total_batches": review.total_batches,
                "successful_batches": review.successful_batches,
                "created_at": review.created_at
            }
            for review in reviews
        ]
    }


# Get a specific saved code review report
@app.get("/github/reviews/{review_id}")
def get_code_review_by_id(
    review_id: int,
    db: Session = Depends(get_db),
    current_user: UserModel = Depends(get_current_user)
):
    review = db.query(CodeReviewModel).filter(
        CodeReviewModel.id == review_id,
        CodeReviewModel.user_id == current_user.id
    ).first()

    if not review:
        raise HTTPException(
            status_code=404,
            detail="Code review report not found"
        )

    return {
        "review_id": review.id,
        "repository_name": review.repository_name,
        "total_files": review.total_files,
        "total_batches": review.total_batches,
        "successful_batches": review.successful_batches,
        "report": review.report,
        "created_at": review.created_at
    }



# Disconnect GitHub account
@app.delete("/github/disconnect")
def disconnect_github(
    db: Session = Depends(get_db),
    current_user: UserModel = Depends(get_current_user)
):
    account = db.query(GitHubAccountModel).filter(
        GitHubAccountModel.user_id == current_user.id
    ).first()

    if not account:
        raise HTTPException(
            status_code=404,
            detail="GitHub account is not connected"
        )

    db.delete(account)
    db.commit()

    return {
        "message": "GitHub account disconnected successfully"
    }




# Delete a saved code review report
@app.delete("/github/reviews/{review_id}")
def delete_code_review(
    review_id: int,
    db: Session = Depends(get_db),
    current_user: UserModel = Depends(get_current_user)
):
    review = db.query(CodeReviewModel).filter(
        CodeReviewModel.id == review_id,
        CodeReviewModel.user_id == current_user.id
    ).first()

    if not review:
        raise HTTPException(
            status_code=404,
            detail="Code review report not found"
        )

    db.delete(review)
    db.commit()

    return {
        "message": "Code review report deleted successfully",
        "review_id": review_id
    }