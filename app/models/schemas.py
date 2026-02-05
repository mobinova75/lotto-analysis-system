"""
Pydantic 데이터 모델
"""
from pydantic import BaseModel, Field, field_validator
from datetime import datetime
from typing import List, Dict, Optional


class LottoNumbers(BaseModel):
    """로또 번호 모델"""
    numbers: List[int] = Field(..., min_length=6, max_length=6)

    @field_validator('numbers')
    @classmethod
    def validate_numbers(cls, v):
        """번호 검증"""
        # 범위 검증
        if not all(1 <= num <= 45 for num in v):
            raise ValueError("모든 번호는 1-45 범위여야 합니다")

        # 중복 검증
        if len(set(v)) != len(v):
            raise ValueError("중복된 번호가 있습니다")

        # 정렬된 리스트로 반환
        return sorted(v)


class DrawInfo(BaseModel):
    """회차 정보 모델"""
    draw_number: int = Field(..., gt=0)
    draw_date: str
    numbers: List[int]
    bonus_number: int = Field(..., ge=1, le=45)
    first_prize_amount: int = Field(..., ge=0)
    first_prize_winners: int = Field(..., ge=0)
    total_sell_amount: int = Field(..., ge=0)


class StatisticsResponse(BaseModel):
    """통계 응답 모델"""
    total_draws: int
    number_frequency: Dict[int, int]
    most_frequent: List[Dict[str, int]]
    least_frequent: List[Dict[str, int]]
    odd_even_ratio: Dict[str, float]
    number_ranges: Dict[str, int]
    bonus_frequency: Dict[int, int]


class UpdateResponse(BaseModel):
    """업데이트 응답 모델"""
    success: bool
    message: str
    new_draws_count: int = 0
    total_draws: int = 0
    last_draw_number: Optional[int] = None


class CollectResponse(BaseModel):
    """수집 응답 모델"""
    success: bool
    message: str
    total_draws: int = 0
    start_draw: Optional[int] = None
    end_draw: Optional[int] = None


class ErrorResponse(BaseModel):
    """에러 응답 모델"""
    error: str
    detail: Optional[str] = None
