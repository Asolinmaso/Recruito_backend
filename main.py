from fastapi import FastAPI, Depends, HTTPException, UploadFile, File
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from pydantic import BaseModel
from typing import List, Optional
from datetime import datetime
import uuid
import os
import tempfile
from pathlib import Path
import PyPDF2
from io import BytesIO

from config import settings
from database import get_db, init_db, Conversation, Message
from chatbot import RecruitoChatbot
from vector_store import VectorStore

app = FastAPI(title="Recruito Chatbot API", version="1.0.0")

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize chatbot
chatbot = RecruitoChatbot()

# Initialize database on startup
@app.on_event("startup")
async def startup_event():
    init_db()


# Request/Response models
class ChatMessage(BaseModel):
    role: str
    content: str


class ChatRequest(BaseModel):
    message: str
    session_id: Optional[str] = None
    resume_id: Optional[str] = None


class ChatResponse(BaseModel):
    response: str
    session_id: str
    timestamp: datetime


class ConversationResponse(BaseModel):
    session_id: str
    messages: List[ChatMessage]
    created_at: datetime
    updated_at: datetime


class ResumeUploadResponse(BaseModel):
    message: str
    resume_id: str
    extracted_skills: List[str]
    matched_jobs: int


@app.get("/")
async def root():
    return {"message": "Recruito Chatbot API", "status": "running"}


@app.get("/health")
async def health():
    return {"status": "healthy"}


@app.post("/upload-resume", response_model=ResumeUploadResponse)
async def upload_resume(file: UploadFile = File(...)):
    """Upload and process a resume PDF"""
    try:
        # Validate file type
        if not file.filename.lower().endswith('.pdf'):
            raise HTTPException(status_code=400, detail="Only PDF files are supported")

        # Read PDF content
        pdf_content = await file.read()
        pdf_file = BytesIO(pdf_content)

        # Extract text from PDF
        pdf_reader = PyPDF2.PdfReader(pdf_file)
        resume_text = ""
        for page in pdf_reader.pages:
            resume_text += page.extract_text() + "\n"

        if not resume_text.strip():
            raise HTTPException(status_code=400, detail="Could not extract text from PDF")

        # Generate resume ID
        resume_id = str(uuid.uuid4())

        # Extract basic skills (simple keyword matching)
        skills_keywords = [
            "python", "java", "javascript", "react", "node.js", "django", "flask",
            "aws", "docker", "kubernetes", "sql", "mongodb", "git", "html", "css",
            "typescript", "angular", "vue.js", "redux", "graphql", "rest api",
            "machine learning", "tensorflow", "pytorch", "pandas", "numpy"
        ]

        extracted_skills = []
        resume_lower = resume_text.lower()
        for skill in skills_keywords:
            if skill in resume_lower:
                extracted_skills.append(skill.title())

        # Save resume to ChromaDB vector store for job matching
        vector_store = VectorStore()
        try:
            vector_store.add_resume(
                text=resume_text,
                metadata={
                    "source": "resumes",
                    "resume_id": resume_id,
                    "filename": file.filename,
                    "skills": extracted_skills,
                    "uploaded_at": datetime.utcnow().isoformat()
                }
            )
        except Exception as e:
            print(f"Warning: Could not save resume to vector store: {e}")

        # Find matching jobs
        matching_jobs = 0
        if extracted_skills:
            try:
                # Use ChromaDB's job matching method - get more results
                matching_jobs_results = vector_store.find_matching_jobs_for_resume(extracted_skills, k=10)
                matching_jobs = len(matching_jobs_results)
                print(f"Found {matching_jobs} matching jobs for resume: {extracted_skills}")
            except Exception as e:
                print(f"Warning: Could not find matching jobs: {e}")
                import traceback
                traceback.print_exc()

        return ResumeUploadResponse(
            message="Resume uploaded and processed successfully",
            resume_id=resume_id,
            extracted_skills=extracted_skills,
            matched_jobs=matching_jobs
        )

    except PyPDF2.errors.PdfReadError:
        raise HTTPException(status_code=400, detail="Invalid PDF file")
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error processing resume: {str(e)}")


@app.post("/chat", response_model=ChatResponse)
async def chat(request: ChatRequest, db: Session = Depends(get_db)):
    """Main chat endpoint"""
    try:
        # Get or create conversation
        if request.session_id:
            conversation = db.query(Conversation).filter(
                Conversation.session_id == request.session_id
            ).first()
            if not conversation:
                raise HTTPException(status_code=404, detail="Session not found")
        else:
            # Create new conversation
            session_id = str(uuid.uuid4())
            conversation = Conversation(session_id=session_id)
            db.add(conversation)
            db.commit()
            db.refresh(conversation)
        
        # Get conversation history
        history_messages = db.query(Message).filter(
            Message.conversation_id == conversation.id
        ).order_by(Message.created_at).all()
        
        conversation_history = [
            {"role": msg.role, "content": msg.content}
            for msg in history_messages
        ]
        
        # Initialize vector store
        vector_store = VectorStore()

        # Get response from chatbot
        # If resume_id is provided, include resume context for job matching
        response_text = None  # Initialize response_text
        if request.resume_id:
            try:
                # Find the resume from ChromaDB
                resume_data = vector_store.get_resume(request.resume_id)
                resume_results = [resume_data] if resume_data else []

                if resume_results:
                    resume_data = resume_results[0]
                    resume_skills = resume_data.metadata.get("skills", [])

                    # Find matching job postings based on resume skills
                    if resume_skills:
                        job_query = f"jobs requiring {' or '.join(resume_skills[:5])}"
                        job_results = vector_store.similarity_search(job_query, k=10)  # Get more results
                        matching_jobs = [r for r in job_results if r.metadata.get("source") == "job_postings"]

                        if matching_jobs:
                            job_summaries = []
                            for i, job in enumerate(matching_jobs[:10], 1):  # Show up to 10 jobs to match the count shown in upload
                                company = job.metadata.get("company", "Unknown Company")
                                skills = job.metadata.get("skills", [])
                                location = job.metadata.get("location", "Location not specified")
                                department = job.metadata.get("department", "Various Roles")
                                job_summaries.append(f"{i}. **{company}** - {department} ({location})\n   Required Skills: {', '.join(skills[:4])}")

                            # Check if user is asking about companies/jobs
                            message_lower = request.message.lower()
                            keyword_match = any(keyword in message_lower for keyword in ["companies", "jobs", "matches", "opportunities", "matching"])
                            if keyword_match and len(matching_jobs) > 0:
                                # Return direct response for job/company queries
                                response_text = f"Based on your uploaded resume with skills: {', '.join(resume_skills)}, here are {len(matching_jobs)} matching job opportunities I found:\n\n" + "\n\n".join(job_summaries)
                            elif keyword_match:
                                # No jobs found, but user asked about jobs
                                response_text = f"I analyzed your resume and found these skills: {', '.join(resume_skills)}, but I couldn't find any matching job opportunities in our current database. This might be because the jobs require different skill combinations or experience levels."
                            else:
                                # Use AI for other questions with context
                                response_text = await chatbot.chat(
                                    f"{request.message}\n\nBased on your uploaded resume with skills: {', '.join(resume_skills)}, here are {len(matching_jobs)} matching job opportunities I found:\n\n" + "\n\n".join(job_summaries),
                                    conversation_history
                                )
                        else:
                            # No matching jobs found
                            response_text = f"I found your resume skills: {', '.join(resume_skills)}, but couldn't find any matching job opportunities at this time. Let me help you find suitable job opportunities."

            except Exception as e:
                print(f"Warning: Could not retrieve resume context: {e}")
                response_text = await chatbot.chat(request.message, conversation_history)
        else:
            # No resume_id provided
            response_text = await chatbot.chat(request.message, conversation_history)

        # Fallback if response_text is still None
        if response_text is None:
            response_text = await chatbot.chat(request.message, conversation_history)

        # Save user message
        user_message = Message(
            conversation_id=conversation.id,
            role="user",
            content=request.message
        )
        db.add(user_message)
        
        # Save assistant message
        assistant_message = Message(
            conversation_id=conversation.id,
            role="assistant",
            content=response_text
        )
        db.add(assistant_message)
        
        # Update conversation timestamp
        conversation.updated_at = datetime.utcnow()
        
        db.commit()
        
        return ChatResponse(
            response=response_text,
            session_id=conversation.session_id,
            timestamp=datetime.utcnow()
        )
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/conversations/{session_id}", response_model=ConversationResponse)
async def get_conversation(session_id: str, db: Session = Depends(get_db)):
    """Get conversation history"""
    conversation = db.query(Conversation).filter(
        Conversation.session_id == session_id
    ).first()
    
    if not conversation:
        raise HTTPException(status_code=404, detail="Conversation not found")
    
    messages = db.query(Message).filter(
        Message.conversation_id == conversation.id
    ).order_by(Message.created_at).all()
    
    return ConversationResponse(
        session_id=conversation.session_id,
        messages=[
            ChatMessage(role=msg.role, content=msg.content)
            for msg in messages
        ],
        created_at=conversation.created_at,
        updated_at=conversation.updated_at
    )


@app.delete("/conversations/{session_id}")
async def delete_conversation(session_id: str, db: Session = Depends(get_db)):
    """Delete a conversation"""
    conversation = db.query(Conversation).filter(
        Conversation.session_id == session_id
    ).first()
    
    if not conversation:
        raise HTTPException(status_code=404, detail="Conversation not found")
    
    # Delete messages
    db.query(Message).filter(
        Message.conversation_id == conversation.id
    ).delete()
    
    # Delete conversation
    db.delete(conversation)
    db.commit()
    
    return {"message": "Conversation deleted successfully"}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host=settings.host, port=settings.port)

