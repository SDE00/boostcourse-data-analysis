# 📊 원본 데이터 (Raw Data & Preprocessing)

## 폴더 설명
전처리 과정을 거친 데이터 파일들입니다. 원본부터 최종 정규화 버전까지 포함합니다.

## 파일 목록

| 파일명 | 설명 | 상태 |
|--------|------|------|
| `online_sales_advanced_unformatted.xlsx` | 원본 데이터 | 데이터 포맷 정렬 전 |
| `online_sales_advanced_clean.xlsx` | 정제된 데이터 | 이상치 제거 |
| `online_sales_advanced_cleaned.xlsx` | 정리된 데이터 | Null 값 처리 |
| `online_sales_advanced_normalized_v2.xlsx` | **최종 데이터** (권장) | ✅ 분석 완료 |

## 📈 최종 데이터 사양 (normalized_v2)
- **행 수**: 8,000건
- **고객 수**: 8,000명
- **기간**: 2023.01.01 ~ 2024.12.31 (24개월)
- **결측치**: 0개 (완벽 정제)
- **총 매출**: 453.9억원

## 📋 컬럼 정보
```
1. 고객ID (ID): 8000명 고유 ID
2. 주문일자 (Date): YYYY-MM-DD 형식
3. 상품카테고리 (Category): 8개 카테고리
4. 구매금액 (Amount): 금액 단위는 만원
5. 방문경로 (Channel): 8개 마케팅 채널
6. 재구매여부 (Repurchase): 1(재구매)/0(신규)
7. 지역 (Region): 10개 지역
```

## 🔧 데이터 품질 지표
- **카테고리**: 스포츠, 생활용품, 식품, 가전, 뷰티, 도서, 전자제품, 패션
- **지역**: 강원도, 경기도, 광주광역시, 대구광역시, 대전광역시, 부산광역시, 서울특별시, 울산광역시, 인천광역시, 제주도
- **채널**: Direct, Email, Facebook, Google Ads, Instagram, Kakao, Naver, YouTube

## 📌 사용 팁
- 분석 시 **normalized_v2.xlsx**를 기본으로 사용하세요
- 전처리 과정을 추적해야 하면 다른 파일들을 참고하세요
- 데이터 딕셔너리는 ../02_분석_결과 폴더의 마크다운 문서를 참고하세요
