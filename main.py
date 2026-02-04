from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, AnyHttpUrl
from typing import Optional, Dict, Any

from service import SiteCrawler, CrawlConfig
from flow_extractor import FlowExtractor
import uvicorn


app = FastAPI()

class AuthConfig(BaseModel):
    # For Authentication
    username: Optional[str] = None
    password: Optional[str] = None
    token: Optional[str] = None


class CrawlConstraints(BaseModel):
    # For constraints
    max_depth: int = 3
    max_pages: int = 30


class CrawlRequest(BaseModel):
    # For request
    start_url: AnyHttpUrl
    auth: Optional[AuthConfig] = None
    constraints: Optional[CrawlConstraints] = None


class CrawlResponse(BaseModel):
    flow: Dict[str, Any]

@app.get("/")
def root():
    return {"message": "Server start"}


@app.post("/crawl", response_model=CrawlResponse)
def crawl_site(payload: CrawlRequest):
    """
    1. Build Bundle
    2. Crawl the site.
    3. Extract User Flow
    """
    try:
        constraints = payload.constraints or CrawlConstraints()

        crawl_config = CrawlConfig(
            max_depth=constraints.max_depth,
            max_pages=constraints.max_pages,
            same_host_only=True,
            auth=payload.auth.dict() if payload.auth else None,
        )

        crawler = SiteCrawler(
            start_url=str(payload.start_url),
            config=crawl_config,
        )
        pages = crawler.crawl()

        extractor = FlowExtractor()
        flow = extractor.build_flows(pages)

        return CrawlResponse(flow=flow)
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


if __name__ == "__main__":
    uvicorn.run( "main:app", host="0.0.0.0", port=8000, reload=True )
