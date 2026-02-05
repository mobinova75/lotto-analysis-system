"""
API 엔드포인트
"""
from fastapi import APIRouter, HTTPException, BackgroundTasks, UploadFile, File
from pathlib import Path
from datetime import datetime
import csv
import io
from app.services.data_service import DataService
from app.services.stats_service import StatisticsService
from app.models.schemas import (
    DrawInfo,
    UpdateResponse,
    CollectResponse,
    StatisticsResponse,
    ErrorResponse
)
from app.core.config import settings
from app.core.exceptions import DrawNotFoundError, LottoAPIException
from fastapi.responses import FileResponse

router = APIRouter(prefix="/api", tags=["API"])

# 서비스 인스턴스
data_service = DataService()
stats_service = StatisticsService(data_service)


# 백그라운드 작업
async def background_collect_all():
    """전체 데이터 수집 (백그라운드)"""
    try:
        await data_service.collect_all_data()
    except Exception as e:
        print(f"백그라운드 수집 오류: {str(e)}")


# 데이터 수집 API
@router.post("/collect", response_model=CollectResponse)
async def collect_all_data(background_tasks: BackgroundTasks):
    """전체 데이터 수집"""
    try:
        # 백그라운드로 실행
        background_tasks.add_task(background_collect_all)

        return CollectResponse(
            success=True,
            message="데이터 수집을 시작했습니다. 백그라운드에서 진행됩니다."
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/update", response_model=UpdateResponse)
async def update_data():
    """증분 업데이트"""
    try:
        result = await data_service.update_data()

        return UpdateResponse(
            success=True,
            message=f"{result['new_draws_count']}개의 새로운 회차를 수집했습니다.",
            new_draws_count=result["new_draws_count"],
            total_draws=result["total_draws"],
            last_draw_number=result["last_draw_number"]
        )
    except LottoAPIException as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# 데이터 조회 API
@router.get("/draws/{draw_number}", response_model=DrawInfo)
def get_draw_by_number(draw_number: int):
    """특정 회차 조회"""
    draw = data_service.get_draw_by_number(draw_number)

    if not draw:
        raise HTTPException(
            status_code=404,
            detail=f"회차 {draw_number}를 찾을 수 없습니다."
        )

    return draw


@router.get("/draws")
def get_draws_by_range(start: int = 1, end: int = 10):
    """회차 범위 조회"""
    draws = data_service.get_draws_by_range(start, end)
    return {"draws": draws, "count": len(draws)}


@router.get("/draws/date-range")
def get_draws_by_date_range(start_date: str, end_date: str):
    """날짜 범위 조회"""
    draws = data_service.get_draws_by_date_range(start_date, end_date)
    return {"draws": draws, "count": len(draws)}


@router.get("/latest", response_model=DrawInfo)
def get_latest_draw():
    """최신 회차 조회"""
    draw = data_service.get_latest_draw()

    if not draw:
        raise HTTPException(
            status_code=404,
            detail="저장된 데이터가 없습니다."
        )

    return draw


@router.get("/info")
def get_data_info():
    """데이터 정보 조회"""
    return data_service.get_data_info()


# 통계 API
@router.get("/statistics")
def get_statistics():
    """전체 통계 요약"""
    try:
        return stats_service.get_statistics_summary()
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/statistics/frequency")
def get_number_frequency():
    """번호 빈도"""
    return stats_service.calculate_number_frequency()


@router.get("/statistics/most-frequent")
def get_most_frequent(top_n: int = 10):
    """최다 출현 번호"""
    return stats_service.get_most_frequent_numbers(top_n)


@router.get("/statistics/least-frequent")
def get_least_frequent(bottom_n: int = 10):
    """최소 출현 번호"""
    return stats_service.get_least_frequent_numbers(bottom_n)


@router.get("/statistics/patterns")
def get_patterns():
    """패턴 분석"""
    return {
        "consecutive": stats_service.analyze_consecutive_patterns(),
        "odd_even": stats_service.analyze_odd_even_ratio(),
        "ranges": stats_service.analyze_number_ranges()
    }


@router.get("/statistics/combinations/{size}")
def get_number_combinations(size: int = 2, top_n: int = 20):
    """번호 조합 분석 (2~6개)"""
    if size < 2 or size > 6:
        raise HTTPException(
            status_code=400,
            detail="조합 크기는 2~6 사이여야 합니다."
        )
    return {
        "combination_size": size,
        "top_n": top_n,
        "combinations": stats_service.analyze_number_combinations(size, top_n)
    }


@router.get("/statistics/combinations")
def get_all_combinations(top_n: int = 10):
    """모든 번호 조합 분석 (2~6개)"""
    return stats_service.get_all_combinations_analysis(top_n)


@router.get("/recommendations")
def get_recommendations():
    """번호 추천 (보너스 포함)"""
    try:
        return stats_service.generate_recommendations()
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# CSV 업로드 API
@router.post("/upload/csv")
async def upload_csv(file: UploadFile = File(...)):
    """CSV 파일 업로드 및 데이터 로드"""
    try:
        # CSV 파일 확인
        if not file.filename.endswith('.csv'):
            raise HTTPException(
                status_code=400,
                detail="CSV 파일만 업로드 가능합니다."
            )

        # 파일 내용 읽기 (여러 인코딩 시도)
        contents = await file.read()
        csv_text = None

        # 다양한 인코딩 시도
        encodings = ['utf-8-sig', 'utf-8', 'cp949', 'euc-kr', 'latin-1']
        for encoding in encodings:
            try:
                csv_text = contents.decode(encoding)
                break
            except (UnicodeDecodeError, LookupError):
                continue

        if csv_text is None:
            raise HTTPException(
                status_code=400,
                detail="파일 인코딩을 읽을 수 없습니다. UTF-8, CP949, EUC-KR 형식을 사용해주세요."
            )

        # 숫자 파싱 헬퍼 함수 (쉼표 제거)
        def parse_number(value):
            """천단위 구분 쉼표를 제거하고 정수로 변환"""
            if not value or value == '':
                return 0
            # 쉼표 제거하고 정수로 변환
            return int(str(value).replace(',', '').strip())

        # CSV 파싱
        csv_reader = csv.DictReader(io.StringIO(csv_text))
        draws = {}

        for row in csv_reader:
            draw_number = row.get('회차')
            if not draw_number:
                continue

            # 추첨일 자동 생성 (2002-12-07부터 매주 토요일)
            from datetime import datetime, timedelta
            start_date = datetime(2002, 12, 7)
            draw_date = start_date + timedelta(weeks=parse_number(draw_number) - 1)

            draw_data = {
                'draw_number': parse_number(draw_number),
                'draw_date': draw_date.strftime('%Y-%m-%d'),
                'numbers': [
                    parse_number(row['번호1']),
                    parse_number(row['번호2']),
                    parse_number(row['번호3']),
                    parse_number(row['번호4']),
                    parse_number(row['번호5']),
                    parse_number(row['번호6'])
                ],
                'bonus_number': parse_number(row['보너스']),
                'first_prize_amount': parse_number(row['1등 당첨금']),
                'first_prize_winners': parse_number(row['1등 당첨수']),
                'second_prize_amount': parse_number(row.get('2등 당첨금', 0)),
                'second_prize_winners': parse_number(row.get('2등 당첨수', 0)),
                'total_sell_amount': parse_number(row.get('총판매금액', 0)) or
                                     (parse_number(row['1등 당첨금']) * max(parse_number(row['1등 당첨수']), 1) * 2)
            }

            draws[str(draw_number)] = draw_data

        if not draws:
            raise HTTPException(
                status_code=400,
                detail="CSV 파일에 유효한 데이터가 없습니다."
            )

        # JSON 형식으로 저장
        data = {
            'last_updated': datetime.now().isoformat(),
            'total_draws': len(draws),
            'draws': draws
        }

        # 파일로 저장
        from app.utils.file_handler import FileHandler
        file_handler = FileHandler()
        file_handler.write_json(settings.lotto_data_file, data)

        return {
            'success': True,
            'message': f'{len(draws)}개 회차 데이터가 성공적으로 로드되었습니다.',
            'total_draws': len(draws)
        }

    except KeyError as e:
        import traceback
        print(f"KeyError in CSV upload: {e}")
        print(traceback.format_exc())
        raise HTTPException(
            status_code=400,
            detail=f"CSV 형식 오류: 필수 컬럼 '{e}' 누락"
        )
    except ValueError as e:
        import traceback
        print(f"ValueError in CSV upload: {e}")
        print(traceback.format_exc())
        raise HTTPException(
            status_code=400,
            detail=f"데이터 형식 오류: {str(e)}"
        )
    except Exception as e:
        import traceback
        print(f"Exception in CSV upload: {type(e).__name__}: {e}")
        print(traceback.format_exc())
        raise HTTPException(
            status_code=500,
            detail=f"파일 처리 오류: {str(e)}"
        )


# CSV 템플릿 다운로드
@router.get("/download/template")
def download_template():
    """CSV 템플릿 파일 다운로드"""
    template_file = settings.DATA_DIR + "/lotto_template.csv"

    if not Path(template_file).exists():
        raise HTTPException(status_code=404, detail="템플릿 파일을 찾을 수 없습니다.")

    return FileResponse(
        path=template_file,
        filename="lotto_template.csv",
        media_type="text/csv"
    )


# 내보내기 API
@router.get("/export/csv")
def export_csv():
    """전체 데이터 CSV 내보내기"""
    try:
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        output_file = settings.export_directory / f"lotto_data_{timestamp}.csv"

        data_service.export_to_csv(output_file)

        return FileResponse(
            path=str(output_file),
            filename=f"lotto_data_{timestamp}.csv",
            media_type="text/csv"
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/export/statistics-csv")
def export_statistics_csv():
    """통계 CSV 내보내기"""
    try:
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        output_file = settings.export_directory / f"statistics_{timestamp}.csv"

        stats_service.export_statistics_to_csv(output_file)

        return FileResponse(
            path=str(output_file),
            filename=f"statistics_{timestamp}.csv",
            media_type="text/csv"
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
