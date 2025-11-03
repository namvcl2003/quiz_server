



from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from routers import generator, chatbot, analytics  # Thêm analytics

app = FastAPI(
    title="Quiz, Chatbot & Analytics API", 
    version="2.0.0",
    description="API for Quiz Generation, Chatbot and Learning Analytics"
)

# Bật CORS cho Flutter / web
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], 
    allow_credentials=True,
    allow_methods=["*"], 
    allow_headers=["*"],
)

# Mount các router
app.include_router(generator.router, prefix="/quiz", tags=["Quiz Generator"])
app.include_router(chatbot.router, prefix="/bot", tags=["Chatbot"])
app.include_router(analytics.router, prefix="/analytics", tags=["Learning Analytics"])  # NEW

@app.get("/")
def root():
    return {
        "status": "ok", 
        "message": "Quiz, Chatbot & Analytics API is running",
        "version": "2.0.0",
        "endpoints": {
            "quiz": "/quiz",
            "chatbot": "/bot",
            "analytics": "/analytics",  # NEW
            "docs": "/docs"
        }
    }

@app.get("/health")
async def health_check():
    """Global health check"""
    return {
        "status": "healthy",
        "services": {
            "quiz": "active",
            "chatbot": "active",
            "analytics": "active"
        }
    }































