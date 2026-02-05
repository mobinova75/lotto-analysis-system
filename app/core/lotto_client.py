"""
동행복권 API 클라이언트
"""
import asyncio
import httpx
from typing import Dict, Any, List, Optional
from app.core.config import settings
from app.core.exceptions import (
    NetworkError,
    DrawNotFoundError,
    InvalidResponseError
)


class LottoAPIClient:
    """로또 API 클라이언트"""

    def __init__(self):
        self.base_url = settings.LOTTO_API_URL
        self.timeout = settings.API_TIMEOUT
        self.max_retries = settings.MAX_RETRIES
        self.rate_limit_delay = settings.RATE_LIMIT_DELAY

    async def fetch_draw(self, draw_number: int) -> Dict[str, Any]:
        """단일 회차 조회"""
        params = {
            "method": "getLottoNumber",
            "drwNo": draw_number
        }

        data = await self._retry_request(params)
        self._validate_response(data, draw_number)

        return {
            "draw_number": data["drwNo"],
            "draw_date": data["drwNoDate"],
            "numbers": sorted([
                data["drwtNo1"],
                data["drwtNo2"],
                data["drwtNo3"],
                data["drwtNo4"],
                data["drwtNo5"],
                data["drwtNo6"]
            ]),
            "bonus_number": data["bnusNo"],
            "first_prize_amount": data["firstWinamnt"],
            "first_prize_winners": data["firstPrzwnerCo"],
            "total_sell_amount": data["totSellamnt"]
        }

    async def fetch_latest_draw_number(self) -> int:
        """최신 회차 번호 조회"""
        # 현재 회차를 확인하기 위해 큰 번호로 시도
        params = {
            "method": "getLottoNumber",
            "drwNo": 9999
        }

        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36',
            'Accept': 'application/json,text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8',
            'Accept-Language': 'ko-KR,ko;q=0.9,en-US;q=0.8,en;q=0.7',
        }

        try:
            async with httpx.AsyncClient(timeout=self.timeout, follow_redirects=True) as client:
                response = await client.get(self.base_url, params=params, headers=headers)
                data = response.json()

                # 최신 회차가 returnValue로 반환됨
                if "drwNo" in data and data["drwNo"] > 0:
                    return data["drwNo"]

                # 또는 이진 검색으로 찾기
                return await self._binary_search_latest()
        except Exception as e:
            raise NetworkError(f"최신 회차 조회 실패: {str(e)}")

    async def _binary_search_latest(self) -> int:
        """이진 검색으로 최신 회차 찾기"""
        left, right = 1, 2000
        latest = 1

        while left <= right:
            mid = (left + right) // 2
            try:
                await self.fetch_draw(mid)
                latest = mid
                left = mid + 1
            except DrawNotFoundError:
                right = mid - 1
            except Exception:
                right = mid - 1

        return latest

    async def fetch_range(self, start: int, end: int,
                         batch_size: int = 10) -> List[Dict[str, Any]]:
        """범위 조회 (비동기 배치)"""
        results = []

        for i in range(start, end + 1, batch_size):
            batch_end = min(i + batch_size - 1, end)
            batch_numbers = range(i, batch_end + 1)

            # 배치 단위로 비동기 요청
            batch_results = await asyncio.gather(*[
                self.fetch_draw(num)
                for num in batch_numbers
            ], return_exceptions=True)

            # 성공한 결과만 추가
            for result in batch_results:
                if isinstance(result, dict):
                    results.append(result)
                elif isinstance(result, DrawNotFoundError):
                    # 회차가 없으면 중단
                    return results

            # 레이트 리미팅
            await asyncio.sleep(self.rate_limit_delay)

        return results

    async def _retry_request(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """재시도 로직"""
        last_exception = None

        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36',
            'Accept': 'application/json,text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8',
            'Accept-Language': 'ko-KR,ko;q=0.9,en-US;q=0.8,en;q=0.7',
        }

        for attempt in range(self.max_retries):
            try:
                async with httpx.AsyncClient(timeout=self.timeout, follow_redirects=True) as client:
                    response = await client.get(self.base_url, params=params, headers=headers)
                    response.raise_for_status()
                    return response.json()
            except httpx.TimeoutException as e:
                last_exception = NetworkError(f"타임아웃: {str(e)}")
            except httpx.HTTPError as e:
                last_exception = NetworkError(f"HTTP 오류: {str(e)}")
            except Exception as e:
                last_exception = NetworkError(f"요청 실패: {str(e)}")

            # 지수 백오프
            if attempt < self.max_retries - 1:
                await asyncio.sleep(2 ** attempt)

        raise last_exception

    def _validate_response(self, data: Dict[str, Any],
                          draw_number: int) -> None:
        """응답 검증"""
        # 회차가 없는 경우
        if data.get("returnValue") == "fail":
            raise DrawNotFoundError(f"회차 {draw_number}를 찾을 수 없습니다")

        # 필수 필드 확인
        required_fields = [
            "drwNo", "drwNoDate",
            "drwtNo1", "drwtNo2", "drwtNo3",
            "drwtNo4", "drwtNo5", "drwtNo6",
            "bnusNo", "firstWinamnt",
            "firstPrzwnerCo", "totSellamnt"
        ]

        missing_fields = [f for f in required_fields if f not in data]
        if missing_fields:
            raise InvalidResponseError(
                f"필수 필드 누락: {', '.join(missing_fields)}"
            )
