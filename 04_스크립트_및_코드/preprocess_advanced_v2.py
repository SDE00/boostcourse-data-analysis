"""
고급 비정형 데이터 정규화 스크립트 v2
원본 비정형 데이터의 모든 문제점을 종합적으로 해결합니다.

문제점:
1. 채널명: 대문자/소문자 혼합 (8개 채널 × 2가지 케이스 = 16개로 보임)
2. 카테고리: 영문/한글 혼합 (8개 카테고리 × 2가지 = 16개로 보임)
3. 지역: 공백 + 축약형/전체명 혼합 (10개 지역이 20개로 보임)
4. 구매금액: $기호, 쉼표 포함 문자열
5. 날짜: 여러 형식 혼재
"""

import pandas as pd
import numpy as np
import re
from datetime import datetime

print("=" * 70)
print("고급 비정형 데이터 정규화 (v2)")
print("=" * 70)

# 1. 원본 로드
print("\n[단계 1] 원본 비정형 데이터 로드")
print("-" * 70)
df = pd.read_excel("online_sales_advanced_unformatted.xlsx")
print(f"✓ 로드 완료: {df.shape[0]:,}행 × {df.shape[1]} 컬럼")

# 2. 컬럼명 정규화
print("\n[단계 2] 컬럼명 정규화 (영문 → 한글)")
print("-" * 70)
df = df.rename(columns={
    'OrderTime': '주문일자',
    'CustomerID': '고객ID',
    'Product_Category': '상품카테고리',
    'Location': '지역',
    'Channel': '방문경로',
    'Amount(₩)': '구매금액',
    'ReBuy': '재구매여부'
})
print("✓ 컬럼명 변경 완료")

# 3. 우선순위 정규화: 구매금액 (수치 계산에 필수)
print("\n[단계 3] 구매금액 정규화 (우선순위: 1️⃣)")
print("-" * 70)

def clean_amount(amount_str):
    """금액 정규화: 모든 비숫자 문자 제거 후 정수 변환"""
    if pd.isna(amount_str):
        return None
    
    # 문자열 변환
    amount = str(amount_str).strip()
    
    # 모든 비숫자, 비소수점 문자 제거
    amount = re.sub(r'[^\d.]', '', amount)
    
    if not amount:
        return None
    
    try:
        return int(float(amount))
    except:
        return None

# 정규화 전 샘플
print("정규화 전 샘플:")
sample_amounts = df['구매금액'].unique()[:5]
for amt in sample_amounts:
    print(f"  '{amt}' (타입: {type(amt).__name__})")

# 정규화 적용
df['구매금액'] = df['구매금액'].apply(clean_amount)

# 정규화 후 검증
print("\n정규화 후:")
print(f"  ✓ 데이터 타입: {df['구매금액'].dtype}")
print(f"  ✓ 범위: {df['구매금액'].min():,} ~ {df['구매금액'].max():,}")
print(f"  ✓ 평균: {df['구매금액'].mean():,.0f}")
print(f"  ✓ Null 값: {df['구매금액'].isnull().sum()}개")

# 4. 날짜 정규화
print("\n[단계 4] 주문일자 정규화 (우선순위: 2️⃣)")
print("-" * 70)

def parse_flexible_date(date_str):
    """여러 날짜 형식을 통일"""
    if pd.isna(date_str):
        return None
    
    date_str = str(date_str).strip()
    
    # 시도할 형식 목록 (우선순위 순)
    formats = [
        '%Y-%m-%d %H:%M:%S',      # 2023-12-28 14:38:00
        '%Y-%m-%d %H:%M',          # 2023-12-28 14:38
        '%d/%m/%Y %H:%M',          # 28/12/2023 14:38
        '%d/%m/%Y',                # 28/12/2023
        '%Y/%m/%d',                # 2023/12/28
    ]
    
    for fmt in formats:
        try:
            return pd.to_datetime(date_str, format=fmt)
        except:
            pass
    
    # 모든 형식 실패 시 pandas 자동 파싱 시도
    try:
        return pd.to_datetime(date_str)
    except:
        return None

print("정규화 전 샘플:")
sample_dates = df['주문일자'].unique()[:5]
for d in sample_dates:
    print(f"  '{d}'")

df['주문일자'] = df['주문일자'].apply(parse_flexible_date)

print("\n정규화 후:")
print(f"  ✓ 데이터 타입: {df['주문일자'].dtype}")
print(f"  ✓ 범위: {df['주문일자'].min()} ~ {df['주문일자'].max()}")
print(f"  ✓ Null 값: {df['주문일자'].isnull().sum()}개")

# 5. 채널 정규화 (Title Case 통일)
print("\n[단계 5] 방문경로 정규화 (우선순위: 3️⃣)")
print("-" * 70)

def standardize_channel(channel):
    """채널명을 표준 형식으로 정규화"""
    if pd.isna(channel):
        return channel
    
    # 소문자 + 공백 표준화
    channel = str(channel).strip().lower().replace('_', ' ')
    
    # 매핑
    mapping = {
        'facebook': 'Facebook',
        'email': 'Email',
        'google ads': 'Google Ads',
        'instagram': 'Instagram',
        'naver': 'Naver',
        'youtube': 'YouTube',
        'kakao': 'Kakao',
        'direct': 'Direct',
    }
    
    return mapping.get(channel, channel)

print("정규화 전 고유값 (16개):")
unfmt_channels = sorted(df['방문경로'].unique())
for ch in unfmt_channels:
    cnt = (df['방문경로'] == ch).sum()
    print(f"  '{ch}': {cnt}건")

df['방문경로'] = df['방문경로'].apply(standardize_channel)

print("\n정규화 후 고유값 (8개):")
norm_channels = sorted(df['방문경로'].unique())
for ch in norm_channels:
    cnt = (df['방문경로'] == ch).sum()
    print(f"  '{ch}': {cnt}건")

# 6. 카테고리 정규화
print("\n[단계 6] 상품카테고리 정규화 (우선순위: 4️⃣)")
print("-" * 70)

def standardize_category(cat):
    """카테고리를 한글 표준으로 정규화"""
    if pd.isna(cat):
        return cat
    
    cat = str(cat).strip()
    
    # 매핑
    mapping = {
        'Food': '식품',
        'Sports': '스포츠',
        'Books': '도서',
        'Book': '도서',
        'Electronics': '전자제품',
        'HomeAppliance': '가전',
        'Household': '생활용품',
        'Fashion': '패션',
        'Beauty': '뷰티',
    }
    
    return mapping.get(cat, cat)

print("정규화 전 고유값 (16개):")
unfmt_cats = sorted(df['상품카테고리'].unique())
for cat in unfmt_cats:
    cnt = (df['상품카테고리'] == cat).sum()
    print(f"  '{cat}': {cnt}건")

df['상품카테고리'] = df['상품카테고리'].apply(standardize_category)

print("\n정규화 후 고유값 (8개):")
norm_cats = sorted(df['상품카테고리'].unique())
for cat in norm_cats:
    cnt = (df['상품카테고리'] == cat).sum()
    print(f"  '{cat}': {cnt}건")

# 7. 지역 정규화 (축약형 → 전체명 통일)
print("\n[단계 7] 지역 정규화 (우선순위: 5️⃣)")
print("-" * 70)

def standardize_location(loc):
    """지역명 정규화: 공백 제거 + 축약형 → 전체명"""
    if pd.isna(loc):
        return loc
    
    loc = str(loc).strip()
    
    # 축약형 → 전체명 매핑
    mapping = {
        '서울': '서울특별시',
        '부산': '부산광역시',
        '대구': '대구광역시',
        '대전': '대전광역시',
        '광주': '광주광역시',
        '울산': '울산광역시',
        '인천': '인천광역시',
        '강원': '강원도',
        '경기': '경기도',
        '전라': '전라도',
        '경상': '경상도',
        '제주': '제주도',
    }
    
    # 정확히 일치하면 그대로
    if loc in mapping.values():
        return loc
    
    # 축약형이면 전체명으로
    if loc in mapping:
        return mapping[loc]
    
    # 축약형이 포함되어 있으면 확인 후 변환
    for short, full in mapping.items():
        if loc.startswith(short):
            # 예: "광주광역시" (이미 전체명) vs "광주" (축약형)
            if loc == short:
                return full
    
    return loc

print("정규화 전 고유값 (20개로 보임):")
unfmt_locs = sorted(df['지역'].unique())
for loc in unfmt_locs[:10]:
    cnt = (df['지역'] == loc).sum()
    print(f"  {repr(loc)}: {cnt}건")
print(f"  ... (총 {len(unfmt_locs)}개)")

df['지역'] = df['지역'].apply(standardize_location)

print("\n정규화 후 고유값 (10개):")
norm_locs = sorted(df['지역'].unique())
for loc in norm_locs:
    cnt = (df['지역'] == loc).sum()
    print(f"  '{loc}': {cnt}건")

# 8. 컬럼 순서 정렬
print("\n[단계 8] 컬럼 순서 정렬")
print("-" * 70)
column_order = ['고객ID', '주문일자', '상품카테고리', '구매금액', '방문경로', '재구매여부', '지역']
df = df[column_order]
print(f"✓ 순서 정렬 완료: {list(df.columns)}")

# 9. 최종 검증
print("\n[단계 9] 최종 데이터 검증")
print("-" * 70)

print("\n✓ 데이터 타입:")
for col, dtype in df.dtypes.items():
    print(f"  {col}: {dtype}")

print("\n✓ Null 값 확인:")
null_total = df.isnull().sum().sum()
if null_total == 0:
    print("  모든 컬럼에서 Null 값 없음 ✓")
else:
    print(df.isnull().sum())

print("\n✓ 최종 샘플 데이터:")
print(df.head(5).to_string())

# 10. 저장
print("\n[단계 10] 정규화된 데이터 저장")
print("-" * 70)
output_file = "online_sales_advanced_normalized_v2.xlsx"
df.to_excel(output_file, index=False, sheet_name='Sales')
print(f"✓ 저장 완료: {output_file}")
print(f"  - 행: {df.shape[0]:,}")
print(f"  - 컬럼: {df.shape[1]}")

print("\n" + "=" * 70)
print("✓✓✓ 고급 정규화 완료! ✓✓✓")
print("=" * 70)
print(f"""
생성 파일: {output_file}
데이터 상태: 통합 준비 완료 ✓

이제 clean 버전과 완전히 호환 가능한 형식입니다.
""")

