"""
데이터 서비스 테스트
"""
import pytest
import asyncio
from pathlib import Path
import tempfile
import shutil
from app.services.data_service import DataService
from app.core.config import settings


@pytest.fixture
def temp_data_dir():
    """임시 데이터 디렉토리"""
    temp_dir = tempfile.mkdtemp()
    yield Path(temp_dir)
    shutil.rmtree(temp_dir)


@pytest.fixture
def data_service(temp_data_dir, monkeypatch):
    """데이터 서비스 픽스처"""
    # 임시 디렉토리 사용
    monkeypatch.setattr(settings, 'DATA_DIR', str(temp_data_dir))
    monkeypatch.setattr(
        settings,
        'lotto_data_file',
        temp_data_dir / 'lotto_data.json'
    )
    return DataService()


@pytest.mark.asyncio
async def test_update_data_empty(data_service):
    """빈 데이터에서 업데이트 테스트"""
    result = await data_service.update_data()

    assert result["new_draws_count"] > 0
    assert result["total_draws"] > 0
    assert result["last_draw_number"] > 0


def test_get_draw_by_number_not_found(data_service):
    """존재하지 않는 회차 조회 테스트"""
    draw = data_service.get_draw_by_number(1)
    assert draw is None


def test_get_all_draws_empty(data_service):
    """빈 데이터 조회 테스트"""
    draws = data_service.get_all_draws()
    assert draws == []


def test_get_data_info_empty(data_service):
    """빈 데이터 정보 조회 테스트"""
    info = data_service.get_data_info()

    assert info["total_draws"] == 0
    assert info["has_data"] is False
    assert info["last_updated"] is None


def test_export_to_csv_empty(data_service, temp_data_dir):
    """빈 데이터 CSV 내보내기 테스트"""
    output_file = temp_data_dir / "test.csv"
    data_service.export_to_csv(output_file)

    # 빈 데이터는 파일 생성 안 함
    assert not output_file.exists()
