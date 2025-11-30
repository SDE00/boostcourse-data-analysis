# 📝 스크립트 및 코드 (Scripts & Code)

## 폴더 설명
데이터 전처리 및 분석 과정에서 사용된 Python 스크립트들과 중간 산출물입니다.

## 📂 파일 분류

### 1️⃣ Python 스크립트 (전처리)

| 파일명 | 설명 | 용도 |
|--------|------|------|
| `preprocess_unformatted.py` | 원본 데이터 정규화 | 초기 데이터 정제 |
| `preprocess_advanced_v2.py` | 고급 전처리 (최종) | 결측치 처리 + 유효성 검증 |
| `검증_및_비교.py` | 전처리 과정 검증 | 데이터 품질 확인 |

### 2️⃣ Python 스크립트 (분석)

| 파일명 | 설명 | 출력 |
|--------|------|------|
| `EDA_분석.py` | 탐색적 데이터 분석 | 통계 지표, 분포 분석 |

### 3️⃣ 실행 결과 (중간 산출물)

| 파일명 | 내용 | 용도 |
|--------|------|------|
| `EDA_분석_결과.txt` | EDA 분석 결과 (텍스트) | 통계 지표 검토 |
| `최종_결과_요약.txt` | 최종 분석 결과 요약 | 분석 결과 확인 |
| `analysis_results.json` | 분석 결과 (JSON) | 자동화/API 통합용 |

---

## 🔧 스크립트 실행 방법

### 전처리 실행
```bash
# 초기 전처리
python3 preprocess_unformatted.py

# 최종 전처리 (고급)
python3 preprocess_advanced_v2.py

# 데이터 검증
python3 검증_및_비교.py
```

### 분석 실행
```bash
# EDA 분석
python3 EDA_분석.py
```

---

## 📊 데이터 처리 파이프라인

```
원본 데이터
    ↓
preprocess_unformatted.py (포맷 정규화)
    ↓
preprocess_advanced_v2.py (고급 전처리)
    ↓
검증_및_비교.py (품질 검증)
    ↓
온라인_판매_데이터_정규화.xlsx ✅
    ↓
EDA_분석.py (탐색적 분석)
    ↓
분석 결과 (JSON, TXT)
```

---

## 💾 출력 파일 위치

| 스크립트 | 출력 파일 | 위치 |
|---------|---------|------|
| `preprocess_advanced_v2.py` | online_sales_advanced_normalized_v2.xlsx | 01_원본_데이터/ |
| `EDA_분석.py` | EDA_분석_결과.txt | 현재 폴더 |
| 전체 분석 | 분석 노트북 결과 | 02_분석_결과/ |

---

## 🔍 코드 구조

### preprocess_advanced_v2.py
- 데이터 로드 및 정제
- 결측치 처리
- 데이터 타입 변환
- 유효성 검증
- 최종 저장

### EDA_분석.py
- 기술통계 (Descriptive Statistics)
- 분포 분석 (Distribution Analysis)
- 상관관계 분석 (Correlation Analysis)
- 이상치 탐지 (Outlier Detection)

### 검증_및_비교.py
- 전/후 데이터 비교
- 품질 지표 확인
- 로그 출력

---

## 📝 참고사항

- **Python 버전**: 3.9.6 이상
- **필수 라이브러리**: pandas, numpy, openpyxl
- **한글 폰트**: NotoSansKR-VariableFont_wght.ttf (01_원본_데이터에 위치)

---

## 🔄 재실행 시 주의사항

1. **입력 데이터 확인**: 스크립트 상단의 파일 경로 확인
2. **출력 경로 확인**: 결과 파일이 저장될 위치 확인
3. **라이브러리 설치**: 필요시 `pip install -r requirements.txt` 실행
4. **권한 확인**: 폴더에 쓰기 권한이 있는지 확인

---

**최종 업데이트**: 2025년 11월 30일
