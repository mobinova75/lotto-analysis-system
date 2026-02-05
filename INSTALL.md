# 설치 및 실행 가이드

## 시스템 요구사항

- Python 3.9 이상
- pip (Python 패키지 관리자)
- 인터넷 연결 (로또 API 접근)

## 설치 단계

### 1. 가상환경 생성 및 활성화

**Windows:**
```bash
python -m venv venv
venv\Scripts\activate
```

**Linux/Mac:**
```bash
python3 -m venv venv
source venv/bin/activate
```

### 2. 의존성 설치

```bash
pip install -r requirements.txt
```

설치될 패키지:
- FastAPI (웹 프레임워크)
- Uvicorn (ASGI 서버)
- httpx (비동기 HTTP 클라이언트)
- Pandas (데이터 처리)
- Jinja2 (템플릿 엔진)
- Pydantic (데이터 검증)
- pytest (테스트)

### 3. 환경 변수 설정 (선택사항)

```bash
cp .env.example .env
```

`.env` 파일을 열어 필요한 설정을 수정하세요:
- `HOST`: 서버 호스트 (기본: 0.0.0.0)
- `PORT`: 서버 포트 (기본: 8000)
- `DEBUG`: 디버그 모드 (기본: True)

## 실행 방법

### 방법 1: run.py 사용 (권장)

```bash
python run.py
```

### 방법 2: uvicorn 직접 실행

```bash
uvicorn app.main:app --reload
```

### 방법 3: 프로덕션 모드

```bash
uvicorn app.main:app --host 0.0.0.0 --port 8000 --workers 4
```

## 접속 주소

서버가 시작되면 다음 주소로 접속할 수 있습니다:

- **메인 페이지**: http://localhost:8000
- **통계 페이지**: http://localhost:8000/statistics
- **검색 페이지**: http://localhost:8000/search
- **API 문서 (Swagger)**: http://localhost:8000/docs
- **API 문서 (ReDoc)**: http://localhost:8000/redoc

## 초기 데이터 수집

### 증분 업데이트 (빠름)
최신 회차 몇 개만 수집:
```bash
curl -X POST http://localhost:8000/api/update
```

또는 웹 UI에서 "데이터 업데이트" 버튼 클릭

### 전체 수집 (느림, 10-20분 소요)
1회차부터 모든 데이터 수집:
```bash
curl -X POST http://localhost:8000/api/collect
```

또는 웹 UI에서 "전체 데이터 수집" 버튼 클릭

**주의**: 전체 수집은 백그라운드에서 실행되며, API 레이트 리미팅으로 인해 시간이 걸립니다.

## 테스트 실행

### 전체 테스트

```bash
pytest tests/ -v
```

### 특정 테스트 파일

```bash
pytest tests/test_lotto_client.py -v
```

### 커버리지 포함

```bash
pytest --cov=app --cov-report=html
```

커버리지 리포트는 `htmlcov/index.html`에서 확인할 수 있습니다.

## 문제 해결

### 포트가 이미 사용 중인 경우

`.env` 파일에서 `PORT` 변수를 변경하거나:

```bash
uvicorn app.main:app --port 8001
```

### 의존성 설치 오류

pip를 최신 버전으로 업그레이드:

```bash
python -m pip install --upgrade pip
```

### API 타임아웃 오류

`.env` 파일에서 `API_TIMEOUT` 값을 늘리세요:

```
API_TIMEOUT=30
```

### 데이터 파일 오류

`data/` 디렉토리를 삭제하고 다시 수집:

```bash
rm -rf data/
mkdir -p data/exports
```

## 데이터 내보내기

### CSV 내보내기

웹 UI 통계 페이지에서:
- "전체 데이터 CSV" 버튼 클릭
- "통계 데이터 CSV" 버튼 클릭

또는 API 직접 호출:
```bash
curl http://localhost:8000/api/export/csv -o lotto_data.csv
curl http://localhost:8000/api/export/statistics-csv -o statistics.csv
```

## 성능 최적화

### 1. 워커 수 증가 (프로덕션)

```bash
uvicorn app.main:app --workers 4
```

### 2. API 캐싱 활성화

추후 구현 예정 (Redis 사용)

### 3. 데이터베이스 사용

대용량 데이터의 경우 JSON 파일 대신 SQLite/PostgreSQL 사용 권장

## 유지보수

### 데이터 백업

```bash
cp data/lotto_data.json data/lotto_data_backup.json
```

### 자동 업데이트 스크립트 (cron)

```bash
# 매일 오전 9시에 데이터 업데이트
0 9 * * * curl -X POST http://localhost:8000/api/update
```

## 추가 리소스

- FastAPI 문서: https://fastapi.tiangolo.com
- 동행복권 공식 사이트: https://www.dhlottery.co.kr
- 프로젝트 이슈: GitHub Issues

## 라이선스

MIT License
