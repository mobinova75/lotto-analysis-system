"""
FastAPI 메인 애플리케이션
"""
from fastapi import FastAPI, Request
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from fastapi.responses import HTMLResponse
from pathlib import Path
from app.api import endpoints
from app.core.config import settings
from app.core.exceptions import LottoAPIException
from app.utils.file_handler import FileHandler

# FastAPI 앱 초기화
app = FastAPI(
    title="한국 로또 정보 시스템",
    description="동행복권 API를 활용한 로또 정보 수집 및 분석",
    version="1.0.0"
)

# 정적 파일 마운트
app.mount("/static", StaticFiles(directory="static"), name="static")

# 템플릿 설정
templates = Jinja2Templates(directory="templates")

# API 라우터 등록
app.include_router(endpoints.router)


# 예외 핸들러
@app.exception_handler(LottoAPIException)
async def lotto_api_exception_handler(request: Request, exc: LottoAPIException):
    return {
        "error": "API 오류",
        "detail": str(exc)
    }


# 시작 이벤트
@app.on_event("startup")
async def startup_event():
    """애플리케이션 시작 시"""
    # 필요한 디렉토리 생성
    FileHandler.ensure_directories(
        Path(settings.DATA_DIR),
        Path(settings.EXPORT_DIR)
    )
    print("로또 정보 시스템이 시작되었습니다.")


# 웹 페이지 라우트
@app.get("/", response_class=HTMLResponse)
async def index(request: Request):
    """메인 페이지"""
    return templates.TemplateResponse("index.html", {"request": request})


@app.get("/statistics", response_class=HTMLResponse)
async def statistics_page(request: Request):
    """통계 페이지"""
    return templates.TemplateResponse("statistics.html", {"request": request})


@app.get("/search", response_class=HTMLResponse)
async def search_page(request: Request):
    """검색 페이지"""
    return templates.TemplateResponse("search.html", {"request": request})


@app.get("/recommendations", response_class=HTMLResponse)
async def recommendations_page(request: Request):
    """번호 추천 페이지"""
    return templates.TemplateResponse("recommendations.html", {"request": request})


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host=settings.HOST, port=settings.PORT)
