"""
CSV 파일을 시스템 JSON 형식으로 변환하는 스크립트
"""
import csv
import json
from datetime import datetime
from pathlib import Path


def csv_to_json(csv_file, json_file):
    """CSV 파일을 로또 시스템 JSON 형식으로 변환

    Args:
        csv_file: 입력 CSV 파일 경로
        json_file: 출력 JSON 파일 경로
    """
    draws = {}

    # 숫자 파싱 헬퍼 함수 (쉼표 제거)
    def parse_number(value):
        """천단위 구분 쉼표를 제거하고 정수로 변환"""
        if not value or value == '':
            return 0
        return int(str(value).replace(',', '').strip())

    # CSV 읽기
    with open(csv_file, 'r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        for row in reader:
            draw_number = row['회차']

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
                'total_sell_amount': parse_number(row['1등 당첨금']) * max(parse_number(row['1등 당첨수']), 1) * 2
            }

            draws[draw_number] = draw_data

    # JSON 형식으로 저장
    data = {
        'last_updated': datetime.now().isoformat(),
        'total_draws': len(draws),
        'draws': draws
    }

    json_path = Path(json_file)
    json_path.parent.mkdir(parents=True, exist_ok=True)

    with open(json_path, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

    print(f'[OK] JSON file created: {json_path}')
    print(f'Total draws imported: {len(draws)}')
    print(f'Last updated: {data["last_updated"]}')

    return data


if __name__ == '__main__':
    # 경로 설정
    base_dir = Path(__file__).parent.parent
    csv_file = base_dir / 'data' / 'sample_lotto_data.csv'
    json_file = base_dir / 'data' / 'lotto_data.json'

    # 변환 실행
    if csv_file.exists():
        data = csv_to_json(csv_file, json_file)

        # 미리보기
        print('\nData preview:')
        first_draw = list(data['draws'].values())[0]
        print(f"  Draw {first_draw['draw_number']} ({first_draw['draw_date']})")
        print(f"  Numbers: {first_draw['numbers']}")
        print(f"  Bonus: {first_draw['bonus_number']}")
    else:
        print(f'Error: CSV file not found at {csv_file}')
        print('Please run generate_sample_data.py first.')
