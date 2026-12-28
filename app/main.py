
import inspect
from contextlib import asynccontextmanager
from pathlib import Path
from typing import Literal

from fastapi import FastAPI, Request, HTTPException, Body
from fastapi.responses import JSONResponse, FileResponse
from pydantic import BaseModel, Field

from mcp.server.fastmcp import FastMCP, Context
from mcp.server.transport_security import TransportSecuritySettings

from app import genie
from app.database import Base, SessionLocal


# --------------------------------------------------
# DATABASE
# --------------------------------------------------

Base.metadata.create_all(SessionLocal.kw["bind"])


# --------------------------------------------------
# MCP SERVER
# --------------------------------------------------

mcp = FastMCP(
    "Twiggy Genie",
    stateless_http=True,
    json_response=True,
    transport_security=TransportSecuritySettings(
        enable_dns_rebinding_protection=False
    )
)


def user_from(request):
    scheme, _, token = request.headers.get(
        "authorization", ""
    ).partition(" ")

    if scheme.lower() != "bearer":
        return None

    return genie.user_id_for(token)


def register(fn):
    """Expose business functions as authenticated MCP tools."""

    def tool(ctx: Context, **kwargs):
        uid = user_from(ctx.request_context.request)
        return fn(uid, **kwargs)

    params = list(
        inspect.signature(fn).parameters.values()
    )[1:]

    ctx_parameter = inspect.Parameter(
        "ctx",
        inspect.Parameter.KEYWORD_ONLY,
        annotation=Context
    )

    tool.__signature__ = inspect.Signature(
        [ctx_parameter] + [
            p.replace(kind=p.KEYWORD_ONLY)
            for p in params
        ],
        return_annotation=dict
    )

    tool.__annotations__ = {
        **{p.name: p.annotation for p in params},
        "ctx": Context,
        "return": dict
    }

    mcp.add_tool(
        tool,
        name=fn.__name__,
        description=(
            fn.__doc__
            or fn.__name__.replace("_", " ")
        )
    )


for function in genie.TOOLS:
    register(function)


mcp_app = mcp.streamable_http_app()


# --------------------------------------------------
# FASTAPI APPLICATION
# --------------------------------------------------

@asynccontextmanager
async def lifespan(app):
    async with mcp.session_manager.run():
        yield


app = FastAPI(
    title="Twiggy Genie",
    lifespan=lifespan
)


# --------------------------------------------------
# MCP AUTHENTICATION
# --------------------------------------------------

@app.middleware("http")
async def require_token(request: Request, call_next):

    if (
        request.url.path.startswith("/mcp")
        and not user_from(request)
    ):
        return JSONResponse(
            {"detail": "Valid bearer token required"},
            status_code=401
        )

    return await call_next(request)


# --------------------------------------------------
# USER PROFILE
# --------------------------------------------------

class Profile(BaseModel):
    diet: Literal[
        "veg",
        "jain",
        "eggetarian",
        "nonveg"
    ]

    allergens: list[str] = Field(default_factory=list)
    city: str
    budget: float = Field(gt=0)


# --------------------------------------------------
# HEALTH CHECK
# --------------------------------------------------

@app.get("/health")
def health():
    return {"status": "ok"}


# --------------------------------------------------
# CREATE USER TOKEN
# --------------------------------------------------

@app.post("/api/eval/token")
def create_token(profile: Profile):

    try:
        token = genie.new_user(
            **profile.model_dump()
        )

        return {"token": token}

    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error)
        )


# --------------------------------------------------
# TOOL EXECUTION
# --------------------------------------------------

@app.post("/api/tools/{name}")
def run_tool(
    name: str,
    request: Request,
    payload: dict = Body(default_factory=dict)
):

    uid = user_from(request)

    if not uid:
        raise HTTPException(
            status_code=401,
            detail="Valid bearer token required"
        )

    # Find the requested tool
    available_tools = {
        function.__name__: function
        for function in genie.TOOLS
    }

    function = available_tools.get(name)

    if not function:
        raise HTTPException(
            status_code=404,
            detail="Unknown tool"
        )

    # Accept both direct and wrapped request formats.
    # Direct: {"cuisine": "Biryani"}
    # Wrapped: {"args": {"cuisine": "Biryani"}}

    if (
        isinstance(payload, dict)
        and set(payload.keys()) == {"args"}
        and isinstance(payload["args"], dict)
    ):
        tool_args = payload["args"]
    else:
        tool_args = payload

    try:
        from pydantic import validate_call

        validated_function = validate_call(function)

        return validated_function(
            uid,
            **tool_args
        )

    except (ValueError, TypeError) as error:
        raise HTTPException(
            status_code=400,
            detail=str(error)
        )


# --------------------------------------------------
# GEMINI CHAT ROUTER
# --------------------------------------------------

from app.agent import router as chat_router

app.include_router(chat_router)


# --------------------------------------------------
# WEBSITE
# --------------------------------------------------

@app.get("/")
def web_page():

    return FileResponse(
        Path(__file__).parent
        / "web"
        / "index.html"
    )


# --------------------------------------------------
# MCP MOUNT - KEEP THIS LAST
# --------------------------------------------------

app.mount("/", mcp_app)
