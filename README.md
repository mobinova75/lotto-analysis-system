# 한국 로또 정보 수집 및 분석 시스템

동행복권 공식 API를 활용하여 로또 번호를 수집하고 통계 분석을 제공하는 웹 애플리케이션입니다.

## 주요 기능

- 🎲 **데이터 수집**: 1회차부터 최신 회차까지 모든 로또 번호 수집
- 📊 **통계 분석**: 번호별 출현 빈도, 패턴 분석, 홀짝 비율 등
- 🔍 **검색 기능**: 회차별, 날짜별 검색
- 📈 **시각화**: Chart.js를 활용한 직관적인 차트
- 💾 **데이터 내보내기**: CSV 형식으로 내보내기
- 🚀 **RESTful API**: 자동 API 문서화 (Swagger UI)

## 기술 스택

- **백엔드**: Python 3.9+, FastAPI
- **데이터 처리**: Pandas, NumPy
- **프론트엔드**: HTML5, Bootstrap 5, Chart.js
- **HTTP 클라이언트**: httpx (비동기)
- **테스트**: pytest, pytest-asyncio

## 설치 방법

### 1. 가상환경 생성 및 활성화

```bash
# Windows
python -m venv venv
venv\Scripts\activate

# Linux/Mac
python3 -m venv venv
source venv/bin/activate
```

### 2. 의존성 설치

```bash
pip install -r requirements.txt
```

### 3. 환경 변수 설정 (선택사항)

```bash
cp .env.example .env
# .env 파일을 편집하여 필요한 설정 변경
```

## 사용 방법

### 서버 실행

```bash
python run.py
```

또는

```bash
uvicorn app.main:app --reload
```

### 웹 인터페이스 접속

브라우저에서 `http://localhost:8000` 접속

### API 문서

Swagger UI: `http://localhost:8000/docs`
ReDoc: `http://localhost:8000/redoc`

## 주요 API 엔드포인트

### 데이터 수집
- `POST /api/collect` - 전체 데이터 수집
- `POST /api/update` - 증분 업데이트

### 데이터 조회
- `GET /api/draws/{draw_number}` - 특정 회차 조회
- `GET /api/latest` - 최신 회차 조회
- `GET /api/draws` - 회차 범위 조회

### 통계
- `GET /api/statistics` - 전체 통계 요약
- `GET /api/statistics/frequency` - 번호 빈도
- `GET /api/statistics/most-frequent` - 최다 출현 번호

### 내보내기
- `GET /api/export/csv` - CSV 내보내기

## 프로젝트 구조

```
day2_project/
├── app/
│   ├── api/              # API 엔드포인트
│   ├── core/             # 핵심 설정 및 클라이언트
│   ├── services/         # 비즈니스 로직
│   ├── models/           # 데이터 모델
│   └── utils/            # 유틸리티
├── data/                 # 데이터 저장소
├── static/               # 정적 파일 (CSS, JS)
├── templates/            # HTML 템플릿
├── tests/                # 테스트
└── run.py                # 실행 스크립트
```

## 테스트

```bash
# 전체 테스트 실행
pytest tests/ -v

# 커버리지 포함
pytest --cov=app --cov-report=html
```

## 주의사항

- API 레이트 리미팅: 요청 간 0.5초 이상 딜레이 유지
- 전체 데이터 수집 시 시간이 소요될 수 있음 (1000+ 회차)
- 백그라운드에서 수집 작업이 진행됨

## 라이선스

MIT License
