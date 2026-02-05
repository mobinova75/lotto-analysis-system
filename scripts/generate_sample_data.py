"""
샘플 로또 데이터 생성 스크립트
실제 로또 데이터 구조를 따르는 샘플 CSV 파일을 생성합니다.
"""
import csv
import random
from datetime import datetime, timedelta
from pathlib import Path


def generate_lotto_numbers():
    """로또 번호 6개 생성 (1-45, 중복 없음, 정렬)"""
    numbers = random.sample(range(1, 46), 6)
    return sorted(numbers)


def generate_bonus_number(main_numbers):
    """보너스 번호 생성 (메인 번호와 중복 없음)"""
    available = [n for n in range(1, 46) if n not in main_numbers]
    return random.choice(available)


def generate_sample_lotto_data(num_draws=20):
    """샘플 로또 데이터 생성

    Args:
        num_draws: 생성할 회차 수 (기본 20회차)

    Returns:
        list: 로또 데이터 리스트
    """
    data = []
    start_date = datetime(2002, 12, 7)  # 로또 1회 추첨일

    for draw_number in range(1, num_draws + 1):
        # 추첨일 계산 (매주 토요일)
        draw_date = start_date + timedelta(weeks=draw_number - 1)

        # 당첨 번호 생성
        numbers = generate_lotto_numbers()
        bonus = generate_bonus_number(numbers)

        # 상금 및 당첨자 수 (랜덤 생성)
        first_prize_winners = random.randint(0, 15)
        first_prize_amount = random.randint(500_000_000, 3_000_000_000)

        second_prize_winners = random.randint(5, 50)
        second_prize_amount = random.randint(30_000_000, 100_000_000)

        row = {
            '회차': draw_number,
            '번호1': numbers[0],
            '번호2': numbers[1],
            '번호3': numbers[2],
            '번호4': numbers[3],
            '번호5': numbers[4],
            '번호6': numbers[5],
            '보너스': bonus,
            '1등 당첨금': first_prize_amount,
            '1등 당첨수': first_prize_winners,
            '2등 당첨금': second_prize_amount,
            '2등 당첨수': second_prize_winners
        }

        data.append(row)

    return data


def save_to_csv(data, output_file):
    """CSV 파일로 저장

    Args:
        data: 로또 데이터 리스트
        output_file: 출력 파일 경로
    """
    fieldnames = [
        '회차',
        '번호1', '번호2', '번호3', '번호4', '번호5', '번호6',
        '보너스', '1등 당첨금', '1등 당첨수', '2등 당첨금', '2등 당첨수'
    ]

    output_path = Path(output_file)
    output_path.parent.mkdir(parents=True, exist_ok=True)

    with open(output_path, 'w', newline='', encoding='utf-8') as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(data)

    print(f'[OK] CSV file created: {output_path}')
    print(f'Total draws: {len(data)}')


if __name__ == '__main__':
    # 30회차 샘플 데이터 생성
    sample_data = generate_sample_lotto_data(num_draws=30)

    # CSV 파일로 저장
    output_file = Path(__file__).parent.parent / 'data' / 'sample_lotto_data.csv'
    save_to_csv(sample_data, output_file)

    # Preview
    print('\nData preview (first 3 draws):')
    for i, row in enumerate(sample_data[:3], 1):
        print(f"\nDraw {row['회차']}")
        numbers_str = f"{row['번호1']}, {row['번호2']}, {row['번호3']}, {row['번호4']}, {row['번호5']}, {row['번호6']}"
        print(f"  Numbers: {numbers_str}")
        print(f"  Bonus: {row['보너스']}")
        print(f"  1st Prize: {row['1등 당첨금']:,} KRW x {row['1등 당첨수']} winners")
        print(f"  2nd Prize: {row['2등 당첨금']:,} KRW x {row['2등 당첨수']} winners")
