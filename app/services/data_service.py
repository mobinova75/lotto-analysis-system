"""
데이터 수집 및 관리 서비스
"""
from typing import Dict, Any, List, Optional
from datetime import datetime
from pathlib import Path
from app.core.config import settings
from app.core.lotto_client import LottoAPIClient
from app.utils.file_handler import FileHandler
from app.core.exceptions import DrawNotFoundError


class DataService:
    """데이터 수집 및 관리 서비스"""

    def __init__(self):
        self.lotto_client = LottoAPIClient()
        self.file_handler = FileHandler()
        self.data_file = settings.lotto_data_file

    async def collect_all_data(self) -> Dict[str, Any]:
        """전체 데이터 수집"""
        # 최신 회차 확인
        latest_draw = await self.lotto_client.fetch_latest_draw_number()

        # 1회차부터 최신까지 수집
        draws = await self.lotto_client.fetch_range(1, latest_draw)

        # 데이터 저장
        data = {
            "last_updated": datetime.now().isoformat(),
            "total_draws": len(draws),
            "draws": {str(draw["draw_number"]): draw for draw in draws}
        }

        self.file_handler.write_json(self.data_file, data)

        return {
            "total_draws": len(draws),
            "start_draw": 1,
            "end_draw": latest_draw
        }

    async def update_data(self) -> Dict[str, Any]:
        """증분 업데이트"""
        # 로컬 데이터 읽기
        local_data = self.file_handler.read_json(self.data_file)

        # 로컬 최신 회차 확인
        local_latest = 0
        if local_data and "draws" in local_data:
            local_latest = max(
                int(draw_num) for draw_num in local_data["draws"].keys()
            )

        # API 최신 회차 확인
        api_latest = await self.lotto_client.fetch_latest_draw_number()

        # 새 회차 수집
        new_draws = []
        if api_latest > local_latest:
            new_draws = await self.lotto_client.fetch_range(
                local_latest + 1,
                api_latest
            )

            # 기존 데이터에 병합
            if not local_data:
                local_data = {"draws": {}}

            for draw in new_draws:
                local_data["draws"][str(draw["draw_number"])] = draw

            local_data["last_updated"] = datetime.now().isoformat()
            local_data["total_draws"] = len(local_data["draws"])

            # 저장
            self.file_handler.write_json(self.data_file, local_data)

        return {
            "new_draws_count": len(new_draws),
            "total_draws": len(local_data.get("draws", {})),
            "last_draw_number": api_latest
        }

    def get_draw_by_number(self, draw_number: int) -> Optional[Dict[str, Any]]:
        """특정 회차 조회"""
        data = self.file_handler.read_json(self.data_file)

        if not data or "draws" not in data:
            return None

        return data["draws"].get(str(draw_number))

    def get_draws_by_range(self, start: int, end: int) -> List[Dict[str, Any]]:
        """회차 범위 조회"""
        data = self.file_handler.read_json(self.data_file)

        if not data or "draws" not in data:
            return []

        draws = []
        for draw_num in range(start, end + 1):
            draw = data["draws"].get(str(draw_num))
            if draw:
                draws.append(draw)

        return draws

    def get_draws_by_date_range(self, start_date: str,
                                end_date: str) -> List[Dict[str, Any]]:
        """날짜 범위 조회"""
        data = self.file_handler.read_json(self.data_file)

        if not data or "draws" not in data:
            return []

        draws = [
            draw for draw in data["draws"].values()
            if start_date <= draw["draw_date"] <= end_date
        ]

        return sorted(draws, key=lambda x: x["draw_number"])

    def get_all_draws(self) -> List[Dict[str, Any]]:
        """모든 회차 조회"""
        data = self.file_handler.read_json(self.data_file)

        if not data or "draws" not in data:
            return []

        return sorted(
            data["draws"].values(),
            key=lambda x: x["draw_number"]
        )

    def get_latest_draw(self) -> Optional[Dict[str, Any]]:
        """최신 회차 조회"""
        data = self.file_handler.read_json(self.data_file)

        if not data or "draws" not in data or not data["draws"]:
            return None

        latest_num = max(int(k) for k in data["draws"].keys())
        return data["draws"][str(latest_num)]

    def export_to_csv(self, output_file: Path) -> None:
        """CSV로 내보내기"""
        draws = self.get_all_draws()

        if not draws:
            return

        # CSV 데이터 준비
        csv_data = []
        for draw in draws:
            row = {
                "회차": draw["draw_number"],
                "추첨일": draw["draw_date"],
                "번호1": draw["numbers"][0],
                "번호2": draw["numbers"][1],
                "번호3": draw["numbers"][2],
                "번호4": draw["numbers"][3],
                "번호5": draw["numbers"][4],
                "번호6": draw["numbers"][5],
                "보너스": draw["bonus_number"],
                "1등당첨금": draw["first_prize_amount"],
                "1등당첨자수": draw["first_prize_winners"],
                "총판매금액": draw["total_sell_amount"]
            }
            csv_data.append(row)

        fieldnames = [
            "회차", "추첨일",
            "번호1", "번호2", "번호3", "번호4", "번호5", "번호6",
            "보너스", "1등당첨금", "1등당첨자수", "총판매금액"
        ]

        self.file_handler.export_to_csv(output_file, csv_data, fieldnames)

    def get_data_info(self) -> Dict[str, Any]:
        """데이터 정보 조회"""
        data = self.file_handler.read_json(self.data_file)

        if not data or "draws" not in data:
            return {
                "total_draws": 0,
                "last_updated": None,
                "has_data": False
            }

        return {
            "total_draws": data.get("total_draws", 0),
            "last_updated": data.get("last_updated"),
            "has_data": True
        }
