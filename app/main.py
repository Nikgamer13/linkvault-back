from datetime import datetime, timezone
from urllib.parse import urlparse

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field


app = FastAPI(title="LinkVault API", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)

links: list[dict] = []
next_id = 1


class LinkCreate(BaseModel):
    title: str = Field(min_length=1, max_length=120)
    url: str = Field(min_length=5, max_length=500)
    description: str = Field(default="", max_length=500)
    status: str = "activo"


class LinkUpdate(BaseModel):
    title: str | None = Field(default=None, min_length=1, max_length=120)
    url: str | None = Field(default=None, min_length=5, max_length=500)
    description: str | None = Field(default=None, max_length=500)
    status: str | None = None


def analyze_url(url: str) -> tuple[str, str, list[str]]:
    parsed = urlparse(url)
    domain = parsed.netloc.lower()
    path = parsed.path.lower()
    tags: list[str] = []
    resource_type = "recurso"

    if "github.com" in domain:
        resource_type = "repositorio"
        tags.extend(["codigo", "github"])
    elif "youtube.com" in domain or "youtu.be" in domain:
        resource_type = "video"
        tags.append("video")
    elif "stackoverflow.com" in domain:
        resource_type = "consulta tecnica"
        tags.extend(["stackoverflow", "consulta"])
    elif "medium.com" in domain:
        resource_type = "articulo"
        tags.append("articulo")
    elif "figma.com" in domain:
        resource_type = "diseno"
        tags.extend(["figma", "diseno"])
    elif "notion.so" in domain:
        resource_type = "apuntes"
        tags.extend(["notion", "apuntes"])
    elif "drive.google.com" in domain:
        resource_type = "archivo"
        tags.extend(["drive", "archivo"])
    elif "docs." in domain or "/docs/" in path or path.startswith("/docs"):
        resource_type = "documentacion"
        tags.append("documentacion")

    if domain:
        tags.append(domain.split(".")[-2] if "." in domain else domain)

    return domain, resource_type, sorted(set(tags))


def find_link(link_id: int) -> dict | None:
    return next((link for link in links if link["id"] == link_id), None)


@app.get("/health")
def health():
    return {"status": "ok", "service": "linkvault-back"}


@app.get("/links")
def list_links(q: str = "", resource_type: str = ""):
    result = links

    if q:
        term = q.lower()
        result = [
            link
            for link in result
            if term in link["title"].lower()
            or term in link["description"].lower()
            or term in link["url"].lower()
            or term in " ".join(link["tags"]).lower()
        ]

    if resource_type:
        result = [link for link in result if link["resource_type"] == resource_type]

    return result


@app.post("/links", status_code=201)
def create_link(payload: LinkCreate):
    global next_id

    domain, resource_type, tags = analyze_url(payload.url)
    link = {
        "id": next_id,
        "title": payload.title,
        "url": payload.url,
        "description": payload.description,
        "domain": domain,
        "resource_type": resource_type,
        "tags": tags,
        "status": payload.status,
        "created_at": datetime.now(timezone.utc).isoformat(),
    }

    links.append(link)
    next_id += 1
    return link


@app.get("/links/{link_id}")
def get_link(link_id: int):
    link = find_link(link_id)
    if not link:
        raise HTTPException(status_code=404, detail="Link not found")
    return link


@app.put("/links/{link_id}")
def update_link(link_id: int, payload: LinkUpdate):
    link = find_link(link_id)
    if not link:
        raise HTTPException(status_code=404, detail="Link not found")

    data = payload.model_dump(exclude_unset=True)

    if "url" in data:
        domain, resource_type, tags = analyze_url(data["url"])
        data["domain"] = domain
        data["resource_type"] = resource_type
        data["tags"] = tags

    link.update(data)
    return link


@app.delete("/links/{link_id}")
def delete_link(link_id: int):
    for index, link in enumerate(links):
        if link["id"] == link_id:
            return links.pop(index)
    raise HTTPException(status_code=404, detail="Link not found")
