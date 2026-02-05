"""
통계 분석 서비스
"""
from typing import Dict, Any, List
from collections import Counter
from itertools import combinations
from pathlib import Path
from app.services.data_service import DataService
from app.utils.file_handler import FileHandler


class StatisticsService:
    """통계 분석 서비스"""

    def __init__(self, data_service: DataService):
        self.data_service = data_service
        self.file_handler = FileHandler()

    def calculate_number_frequency(self) -> Dict[int, int]:
        """번호별 출현 빈도"""
        all_numbers = []
        draws = self.data_service.get_all_draws()

        for draw in draws:
            all_numbers.extend(draw["numbers"])

        frequency = Counter(all_numbers)

        # 1-45까지 모든 번호 포함 (0으로 초기화)
        return {num: frequency.get(num, 0) for num in range(1, 46)}

    def get_most_frequent_numbers(self, top_n: int = 10) -> List[Dict[str, int]]:
        """최다 출현 번호"""
        frequency = self.calculate_number_frequency()
        sorted_freq = sorted(
            frequency.items(),
            key=lambda x: x[1],
            reverse=True
        )

        return [
            {"number": num, "count": count}
            for num, count in sorted_freq[:top_n]
        ]

    def get_least_frequent_numbers(self, bottom_n: int = 10) -> List[Dict[str, int]]:
        """최소 출현 번호"""
        frequency = self.calculate_number_frequency()
        sorted_freq = sorted(
            frequency.items(),
            key=lambda x: x[1]
        )

        return [
            {"number": num, "count": count}
            for num, count in sorted_freq[:bottom_n]
        ]

    def analyze_consecutive_patterns(self) -> Dict[str, Any]:
        """연속 번호 패턴 분석"""
        draws = self.data_service.get_all_draws()
        consecutive_counts = {
            "0": 0,  # 연속 없음
            "1": 0,  # 2개 연속
            "2": 0,  # 3개 연속
            "3": 0,  # 4개 연속
            "4": 0,  # 5개 연속
            "5": 0   # 6개 연속
        }

        for draw in draws:
            numbers = sorted(draw["numbers"])
            max_consecutive = 0
            current_consecutive = 0

            for i in range(1, len(numbers)):
                if numbers[i] == numbers[i-1] + 1:
                    current_consecutive += 1
                else:
                    max_consecutive = max(max_consecutive, current_consecutive)
                    current_consecutive = 0

            max_consecutive = max(max_consecutive, current_consecutive)
            consecutive_counts[str(max_consecutive)] += 1

        return consecutive_counts

    def analyze_odd_even_ratio(self) -> Dict[str, Any]:
        """홀짝 비율 분석"""
        draws = self.data_service.get_all_draws()
        ratio_counts = {
            "6:0": 0,  # 홀수 6개
            "5:1": 0,
            "4:2": 0,
            "3:3": 0,
            "2:4": 0,
            "1:5": 0,
            "0:6": 0   # 짝수 6개
        }

        for draw in draws:
            odd_count = sum(1 for num in draw["numbers"] if num % 2 == 1)
            even_count = 6 - odd_count
            key = f"{odd_count}:{even_count}"
            ratio_counts[key] += 1

        return ratio_counts

    def analyze_number_ranges(self) -> Dict[str, int]:
        """번호 구간별 분석"""
        draws = self.data_service.get_all_draws()
        range_counts = {
            "1-10": 0,
            "11-20": 0,
            "21-30": 0,
            "31-40": 0,
            "41-45": 0
        }

        for draw in draws:
            for num in draw["numbers"]:
                if 1 <= num <= 10:
                    range_counts["1-10"] += 1
                elif 11 <= num <= 20:
                    range_counts["11-20"] += 1
                elif 21 <= num <= 30:
                    range_counts["21-30"] += 1
                elif 31 <= num <= 40:
                    range_counts["31-40"] += 1
                elif 41 <= num <= 45:
                    range_counts["41-45"] += 1

        return range_counts

    def analyze_bonus_numbers(self) -> Dict[int, int]:
        """보너스 번호 통계"""
        draws = self.data_service.get_all_draws()
        bonus_numbers = [draw["bonus_number"] for draw in draws]

        frequency = Counter(bonus_numbers)

        # 1-45까지 모든 번호 포함
        return {num: frequency.get(num, 0) for num in range(1, 46)}

    def analyze_number_combinations(self, combination_size: int = 2, top_n: int = 20) -> List[Dict[str, Any]]:
        """번호 조합 분석 (2~6개 번호 조합)

        Args:
            combination_size: 조합할 번호 개수 (2~6)
            top_n: 반환할 상위 조합 개수

        Returns:
            가장 많이 출현한 번호 조합 리스트
        """
        if combination_size < 2 or combination_size > 6:
            return []

        draws = self.data_service.get_all_draws()
        combination_counter = Counter()

        for draw in draws:
            numbers = tuple(sorted(draw["numbers"]))
            for combo in combinations(numbers, combination_size):
                combination_counter[combo] += 1

        # 상위 N개 조합 반환
        most_common = combination_counter.most_common(top_n)

        return [
            {
                "numbers": list(combo),
                "count": count,
                "numbers_str": "-".join(map(str, combo))
            }
            for combo, count in most_common
        ]

    def get_all_combinations_analysis(self, top_n: int = 10) -> Dict[str, List[Dict[str, Any]]]:
        """모든 조합 크기(2~6)에 대한 분석

        Args:
            top_n: 각 조합 크기별 반환할 상위 조합 개수

        Returns:
            조합 크기별 분석 결과
        """
        return {
            "combinations_2": self.analyze_number_combinations(2, top_n),
            "combinations_3": self.analyze_number_combinations(3, top_n),
            "combinations_4": self.analyze_number_combinations(4, top_n),
            "combinations_5": self.analyze_number_combinations(5, top_n),
            "combinations_6": self.analyze_number_combinations(6, top_n)
        }

    def get_bonus_frequency(self, top_n: int = 15) -> List[Dict[str, Any]]:
        """보너스 번호 출현 빈도

        Args:
            top_n: 반환할 상위 개수

        Returns:
            보너스 번호 빈도 리스트
        """
        draws = self.data_service.get_all_draws()
        bonus_counter = Counter(d["bonus_number"] for d in draws)

        return [
            {"number": num, "count": count}
            for num, count in bonus_counter.most_common(top_n)
        ]

    def get_combination_with_bonus(self, combination_size: int = 4, min_count: int = 3) -> List[Dict[str, Any]]:
        """조합과 해당 회차의 보너스 번호 분석

        Args:
            combination_size: 조합 크기 (4 또는 5)
            min_count: 최소 출현 횟수

        Returns:
            조합별 출현 정보와 보너스 번호
        """
        draws = self.data_service.get_all_draws()
        combo_draws = {}

        for d in draws:
            nums = tuple(sorted(d["numbers"]))
            for c in combinations(nums, combination_size):
                if c not in combo_draws:
                    combo_draws[c] = []
                combo_draws[c].append({
                    "draw_number": d["draw_number"],
                    "numbers": d["numbers"],
                    "bonus_number": d["bonus_number"]
                })

        results = []
        for combo, info_list in sorted(combo_draws.items(), key=lambda x: -len(x[1])):
            if len(info_list) >= min_count:
                bonus_list = [i["bonus_number"] for i in info_list]
                bonus_freq = Counter(bonus_list).most_common(3)
                results.append({
                    "combination": list(combo),
                    "count": len(info_list),
                    "draws": info_list,
                    "bonus_numbers": bonus_list,
                    "most_common_bonus": bonus_freq
                })

        return results

    def generate_recommendations(self) -> Dict[str, Any]:
        """번호 추천 생성 (보너스 번호 포함)

        Returns:
            추천 번호 세트와 분석 데이터
        """
        draws = self.data_service.get_all_draws()

        # 보너스 번호 빈도
        bonus_freq = self.get_bonus_frequency(15)
        top_bonus = [b["number"] for b in bonus_freq[:3]]

        # 4개 조합 분석 (3회 이상)
        combo_4_analysis = self.get_combination_with_bonus(4, 3)

        # 5개 조합 분석 (2회 이상)
        combo_5_analysis = self.get_combination_with_bonus(5, 2)

        # 최다 출현 번호
        most_frequent = self.get_most_frequent_numbers(15)

        # 추천 생성
        recommendations = []

        # 추천 1: 5개 조합 기반 (가장 강력)
        if combo_5_analysis:
            best_5 = combo_5_analysis[0]
            # 실제 당첨 조합에서 가져오기
            if best_5["draws"]:
                draw_info = best_5["draws"][0]
                recommendations.append({
                    "id": 1,
                    "name": "최고 확률 조합",
                    "numbers": sorted(draw_info["numbers"]),
                    "bonus": draw_info["bonus_number"],
                    "description": f"5개 조합 {best_5['count']}회 출현, {draw_info['draw_number']}회차 실제 당첨번호",
                    "reasons": [
                        f"[{'-'.join(map(str, best_5['combination']))}] 5개 조합 {best_5['count']}회 출현",
                        f"보너스 {draw_info['bonus_number']}번: 실제 당첨 보너스"
                    ]
                })

        # 추천 2: 4개 조합 기반 변형
        if combo_4_analysis:
            best_4 = combo_4_analysis[0]
            if len(best_4["draws"]) >= 2:
                draw_info = best_4["draws"][1]  # 두번째 당첨 회차
                recommendations.append({
                    "id": 2,
                    "name": "핵심 조합 변형",
                    "numbers": sorted(draw_info["numbers"]),
                    "bonus": top_bonus[1] if len(top_bonus) > 1 else top_bonus[0],
                    "description": f"4개 조합 {best_4['count']}회 출현 기반",
                    "reasons": [
                        f"[{'-'.join(map(str, best_4['combination']))}] 4개 조합 {best_4['count']}회 출현",
                        f"보너스 {top_bonus[1] if len(top_bonus) > 1 else top_bonus[0]}번: 전체 상위 출현"
                    ]
                })

        # 추천 3: 핫넘버 믹스
        if combo_4_analysis:
            best_4 = combo_4_analysis[0]
            hot_numbers = [n["number"] for n in most_frequent[:6]]
            # 4개 핵심 조합 + 핫넘버 2개
            combo_nums = set(best_4["combination"])
            additional = [n for n in hot_numbers if n not in combo_nums][:2]
            mixed_numbers = sorted(list(combo_nums) + additional)

            recommendations.append({
                "id": 3,
                "name": "핫넘버 믹스",
                "numbers": mixed_numbers,
                "bonus": top_bonus[2] if len(top_bonus) > 2 else top_bonus[0],
                "description": "핵심 4개 조합 + 최다 출현 번호",
                "reasons": [
                    f"[{'-'.join(map(str, best_4['combination']))}] 핵심 4개 포함",
                    f"추가 번호 {additional}: 최다 출현 핫넘버",
                    f"보너스 {top_bonus[2] if len(top_bonus) > 2 else top_bonus[0]}번: 전체 상위 출현"
                ]
            })

        # 추천 4: 균형 조합 (다른 회차)
        if combo_4_analysis and len(combo_4_analysis[0]["draws"]) >= 3:
            best_4 = combo_4_analysis[0]
            draw_info = best_4["draws"][2]  # 세번째 회차
            recommendations.append({
                "id": 4,
                "name": "균형 조합",
                "numbers": sorted(draw_info["numbers"]),
                "bonus": draw_info["bonus_number"],
                "description": f"{draw_info['draw_number']}회차 실제 당첨번호",
                "reasons": [
                    f"[{'-'.join(map(str, best_4['combination']))}] 핵심 4개 포함",
                    f"{draw_info['draw_number']}회차 실제 당첨 조합",
                    f"보너스 {draw_info['bonus_number']}번: 해당 회차 보너스"
                ]
            })

        return {
            "recommendations": recommendations,
            "bonus_frequency": bonus_freq,
            "top_4_combinations": combo_4_analysis[:5] if combo_4_analysis else [],
            "top_5_combinations": combo_5_analysis[:5] if combo_5_analysis else [],
            "most_frequent_numbers": most_frequent,
            "total_draws": len(draws)
        }

    def get_statistics_summary(self) -> Dict[str, Any]:
        """전체 통계 요약"""
        draws = self.data_service.get_all_draws()

        return {
            "total_draws": len(draws),
            "number_frequency": self.calculate_number_frequency(),
            "most_frequent": self.get_most_frequent_numbers(10),
            "least_frequent": self.get_least_frequent_numbers(10),
            "consecutive_patterns": self.analyze_consecutive_patterns(),
            "odd_even_ratio": self.analyze_odd_even_ratio(),
            "number_ranges": self.analyze_number_ranges(),
            "bonus_frequency": self.analyze_bonus_numbers()
        }

    def export_statistics_to_csv(self, output_file: Path) -> None:
        """통계를 CSV로 내보내기"""
        frequency = self.calculate_number_frequency()

        csv_data = [
            {
                "번호": num,
                "출현횟수": count,
                "출현율": f"{count / max(sum(frequency.values()), 1) * 100:.2f}%"
            }
            for num, count in sorted(frequency.items())
        ]

        fieldnames = ["번호", "출현횟수", "출현율"]
        self.file_handler.export_to_csv(output_file, csv_data, fieldnames)
