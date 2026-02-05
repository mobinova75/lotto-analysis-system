"""
파일 입출력 핸들러
"""
import json
import csv
import shutil
from pathlib import Path
from typing import Dict, Any, List
from datetime import datetime
from app.core.exceptions import DataFileError


class FileHandler:
    """파일 처리 유틸리티"""

    @staticmethod
    def ensure_directories(*paths: Path) -> None:
        """디렉토리 생성 확인"""
        for path in paths:
            if not path.exists():
                path.mkdir(parents=True, exist_ok=True)

    @staticmethod
    def read_json(file_path: Path) -> Dict[str, Any]:
        """JSON 파일 읽기"""
        try:
            if not file_path.exists():
                return {}

            with open(file_path, 'r', encoding='utf-8') as f:
                return json.load(f)
        except json.JSONDecodeError as e:
            raise DataFileError(f"JSON 파싱 오류: {str(e)}")
        except Exception as e:
            raise DataFileError(f"파일 읽기 오류: {str(e)}")

    @staticmethod
    def write_json(file_path: Path, data: Dict[str, Any]) -> None:
        """JSON 파일 쓰기 (원자적)"""
        try:
            # 디렉토리 확인
            FileHandler.ensure_directories(file_path.parent)

            # 임시 파일에 쓰기
            temp_file = file_path.with_suffix('.tmp')
            with open(temp_file, 'w', encoding='utf-8') as f:
                json.dump(data, f, ensure_ascii=False, indent=2)

            # 원본 파일 이동
            shutil.move(str(temp_file), str(file_path))
        except Exception as e:
            # 임시 파일 정리
            if temp_file.exists():
                temp_file.unlink()
            raise DataFileError(f"파일 쓰기 오류: {str(e)}")

    @staticmethod
    def backup_file(file_path: Path) -> Path:
        """파일 백업"""
        if not file_path.exists():
            return None

        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        backup_path = file_path.with_suffix(f'.{timestamp}.bak')

        try:
            shutil.copy2(str(file_path), str(backup_path))
            return backup_path
        except Exception as e:
            raise DataFileError(f"백업 생성 오류: {str(e)}")

    @staticmethod
    def export_to_csv(file_path: Path, data: List[Dict[str, Any]],
                     fieldnames: List[str]) -> None:
        """CSV 파일로 내보내기"""
        try:
            FileHandler.ensure_directories(file_path.parent)

            with open(file_path, 'w', encoding='utf-8-sig', newline='') as f:
                writer = csv.DictWriter(f, fieldnames=fieldnames)
                writer.writeheader()
                writer.writerows(data)
        except Exception as e:
            raise DataFileError(f"CSV 내보내기 오류: {str(e)}")
