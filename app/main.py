import inspect
from contextlib import asynccontextmanager
from typing import Literal
from fastapi import FastAPI, Request, HTTPException
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field
from mcp.server.fastmcp import FastMCP, Context
from mcp.server.transport_security import TransportSecuritySettings
from app import genie
from app.database import Base, SessionLocal

Base.metadata.create_all(SessionLocal.kw["bind"])
mcp = FastMCP("Twiggy Genie", stateless_http=True, json_response=True,
              transport_security=TransportSecuritySettings(enable_dns_rebinding_protection=False))

def user_from(request):
    scheme, _, token = request.headers.get("authorization", "").partition(" ")
    return genie.user_id_for(token) if scheme.lower() == "bearer" else None

def register(fn):
    """Expose fn as an MCP tool. The user id comes from the token, never from the model."""
    def tool(ctx: Context, **kwargs):
        return fn(user_from(ctx.request_context.request), **kwargs)
    params = list(inspect.signature(fn).parameters.values())[1:]
    ctx = inspect.Parameter("ctx", inspect.Parameter.KEYWORD_ONLY, annotation=Context)
    tool.__signature__ = inspect.Signature([ctx] + [p.replace(kind=p.KEYWORD_ONLY) for p in params], return_annotation=dict)
    tool.__annotations__ = {**{p.name: p.annotation for p in params}, "ctx": Context, "return": dict}
    mcp.add_tool(tool, name=fn.__name__, description=(fn.__doc__ or fn.__name__.replace("_", " ")))

for f in genie.TOOLS: register(f)
mcp_app = mcp.streamable_http_app()

@asynccontextmanager
async def lifespan(app):
    async with mcp.session_manager.run():
        yield

app = FastAPI(title="Twiggy Genie", lifespan=lifespan)

@app.middleware("http")
async def require_token(request: Request, call_next):
    if request.url.path.startswith("/mcp") and not user_from(request):
        return JSONResponse({"detail": "Valid bearer token required"}, status_code=401)
    return await call_next(request)

class Profile(BaseModel):
    diet: Literal["veg", "jain", "eggetarian", "nonveg"]
    allergens: list[str] = []
    city: str
    budget: float = Field(gt=0)

@app.get("/health")
def health(): return {"status": "ok"}

@app.post("/api/eval/token")
def token(p: Profile):
    try:
        return {"token": genie.new_user(**p.model_dump())}
    except ValueError as e:
        raise HTTPException(400, str(e))

@app.post("/api/tools/{name}")
def run_tool(name: str, args: dict, request: Request):
    uid = user_from(request)
    if not uid: raise HTTPException(401, "Valid bearer token required")
    fn = {f.__name__: f for f in genie.TOOLS}.get(name)
    if not fn: raise HTTPException(404, "Unknown tool")
    try:
        from pydantic import validate_call
        return validate_call(fn)(uid, **args)
    except (ValueError, TypeError) as e:
        raise HTTPException(400, str(e))

from app.agent import router as chat_router
app.include_router(chat_router)
from pathlib import Path
from fastapi.responses import FileResponse

@app.get("/")
def web_page(): return FileResponse(Path(__file__).parent / "web" / "index.html")

app.mount("/", mcp_app)
