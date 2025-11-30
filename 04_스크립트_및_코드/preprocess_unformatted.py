"""
비정형 데이터(unformatted) 자동 교정 스크립트
online_sales_advanced_unformatted.xlsx를 clean 버전에 맞게 정규화합니다.

정규화 규칙:
1. 컬럼명 변경: 영문 → 한글 표준명
2. 날짜 형식 통일: 여러 포맷 → YYYY-MM-DD HH:MM:SS
3. 채널명 정규화: 소문자/대문자/언더스코어 혼합 → 표준 형식
4. 금액 정규화: 문자열 → 정수형
5. 지역명 정규화: 공백 제거, 일관성 유지
6. 카테고리 정규화: 영문/한글 혼합 → 한글 통일
"""

import pandas as pd
import numpy as np
from datetime import datetime
import re

# 1. 비정형 데이터 읽기
print("=" * 60)
print("단계 1: 비정형 데이터 로드")
print("=" * 60)
df_unformatted = pd.read_excel("online_sales_advanced_unformatted.xlsx")
print(f"✓ 비정형 데이터 로드 완료: {df_unformatted.shape[0]} 행, {df_unformatted.shape[1]} 컬럼")

# 2. 컬럼명 정규화 (영문 → 한글)
print("\n" + "=" * 60)
print("단계 2: 컬럼명 정규화")
print("=" * 60)
column_mapping = {
    'OrderTime': '주문일자',
    'CustomerID': '고객ID',
    'Product_Category': '상품카테고리',
    'Location': '지역',
    'Channel': '방문경로',
    'Amount(₩)': '구매금액',
    'ReBuy': '재구매여부'
}
df = df_unformatted.rename(columns=column_mapping).copy()
print(f"✓ 컬럼명 변경 완료")
print(f"  이전: {list(df_unformatted.columns)}")
print(f"  이후: {list(df.columns)}")

# 3. 날짜 형식 정규화
print("\n" + "=" * 60)
print("단계 3: 날짜 형식 정규화")
print("=" * 60)

def normalize_date(date_str):
    """여러 날짜 형식을 통일된 형식으로 변환"""
    if pd.isna(date_str):
        return None
    
    date_str = str(date_str).strip()
    
    # 이미 올바른 형식인 경우 (YYYY-MM-DD HH:MM:SS)
    try:
        return pd.to_datetime(date_str, format='%Y-%m-%d %H:%M:%S')
    except:
        pass
    
    # DD/MM/YYYY HH:MM 형식
    try:
        return pd.to_datetime(date_str, format='%d/%m/%Y %H:%M')
    except:
        pass
    
    # YYYY-MM-DD HH:MM:SS 형식 (이미 좋음)
    try:
        return pd.to_datetime(date_str)
    except:
        print(f"  ⚠ 변환 실패: {date_str}")
        return None

before_samples = df['주문일자'].head(5).tolist()
df['주문일자'] = df['주문일자'].apply(normalize_date)
after_samples = df['주문일자'].head(5).tolist()

print(f"✓ 날짜 형식 통일 완료")
print(f"  샘플 변경 전: {before_samples[:2]}")
print(f"  샘플 변경 후: {after_samples[:2]}")

# 4. 채널명(방문경로) 정규화
print("\n" + "=" * 60)
print("단계 4: 방문경로 정규화")
print("=" * 60)

def normalize_channel(channel):
    """채널명을 표준 형식으로 정규화"""
    if pd.isna(channel):
        return channel
    
    channel = str(channel).strip().lower()
    
    # 매핑 규칙
    channel_map = {
        'facebook': 'Facebook',
        'email': 'Email',
        'google_ads': 'Google Ads',
        'google ads': 'Google Ads',
        'instagram': 'Instagram',
        'twitter': 'Twitter',
        'organic': 'Organic',
        'direct': 'Direct'
    }
    
    return channel_map.get(channel, channel)

before_channels = df['방문경로'].unique()[:3]
df['방문경로'] = df['방문경로'].apply(normalize_channel)
after_channels = df['방문경로'].unique()[:3]

print(f"✓ 방문경로 정규화 완료")
print(f"  샘플 변경: {before_channels} → {after_channels}")
print(f"  고유값: {df['방문경로'].unique().tolist()}")

# 5. 금액 정규화 (문자열 → 정수형)
print("\n" + "=" * 60)
print("단계 5: 구매금액 정규화")
print("=" * 60)

def normalize_amount(amount):
    """금액을 정수형으로 변환"""
    if pd.isna(amount):
        return None
    
    # 문자열이면 숫자만 추출
    amount_str = str(amount).strip()
    amount_str = re.sub(r'[^\d.]', '', amount_str)  # 숫자와 점 제외 모두 제거
    
    try:
        return int(float(amount_str))
    except:
        return None

before_amounts = df['구매금액'].head(3).tolist()
df['구매금액'] = df['구매금액'].apply(normalize_amount)
after_amounts = df['구매금액'].head(3).tolist()

print(f"✓ 구매금액 정규화 완료 (문자열 → int64)")
print(f"  샘플 변경: {before_amounts} → {after_amounts}")
print(f"  데이터 타입: {df['구매금액'].dtype}")

# 6. 지역명 정규화 (공백 제거 및 일관성)
print("\n" + "=" * 60)
print("단계 6: 지역명 정규화")
print("=" * 60)

def normalize_location(location):
    """지역명의 공백 제거 및 일관성 유지"""
    if pd.isna(location):
        return location
    return str(location).strip()

before_locations = df['지역'].unique()[:5]
df['지역'] = df['지역'].apply(normalize_location)
after_locations = df['지역'].unique()[:5]

print(f"✓ 지역명 정규화 완료 (공백 제거)")
print(f"  변경된 값:")
for before, after in zip(before_locations, after_locations):
    if before != after:
        print(f"    '{before}' → '{after}'")

# 7. 상품 카테고리 정규화 (영문 → 한글 또는 일관성 유지)
print("\n" + "=" * 60)
print("단계 7: 상품카테고리 정규화")
print("=" * 60)

def normalize_category(category):
    """카테고리명을 한글로 통일"""
    if pd.isna(category):
        return category
    
    category = str(category).strip()
    
    # 영문 카테고리를 한글로 변환
    category_map = {
        'Food': '식품',
        'food': '식품',
        'Sports': '스포츠',
        'sports': '스포츠',
        'Book': '도서',
        'book': '도서',
        'Electronics': '전자제품',
        'electronics': '전자제품',
    }
    
    return category_map.get(category, category)

before_categories = df['상품카테고리'].unique()[:3]
df['상품카테고리'] = df['상품카테고리'].apply(normalize_category)
after_categories = df['상품카테고리'].unique()[:3]

print(f"✓ 상품카테고리 정규화 완료")
print(f"  변경 예시: {before_categories} → {after_categories}")
print(f"  고유값: {sorted(df['상품카테고리'].unique().tolist())}")

# 8. 재구매여부 정규화 (이미 표준 형식이지만 확인)
print("\n" + "=" * 60)
print("단계 8: 재구매여부 확인")
print("=" * 60)
print(f"✓ 고유값: {df['재구매여부'].unique().tolist()}")
print(f"  데이터 타입: {df['재구매여부'].dtype}")

# 9. 컬럼 순서를 clean 버전과 맞추기
print("\n" + "=" * 60)
print("단계 9: 컬럼 순서 정렬")
print("=" * 60)
column_order = ['고객ID', '주문일자', '상품카테고리', '구매금액', '방문경로', '재구매여부', '지역']
df = df[column_order]
print(f"✓ 컬럼 순서 정렬 완료: {list(df.columns)}")

# 10. 데이터 타입 확인 및 변환
print("\n" + "=" * 60)
print("단계 10: 데이터 타입 확인 및 변환")
print("=" * 60)
print("✓ 최종 데이터 타입:")
for col, dtype in df.dtypes.items():
    print(f"  {col}: {dtype}")

# 11. 정제된 데이터 저장
print("\n" + "=" * 60)
print("단계 11: 정제된 데이터 저장")
print("=" * 60)
output_file = "online_sales_advanced_cleaned.xlsx"
df.to_excel(output_file, index=False, sheet_name='Sales')
print(f"✓ 정제 완료 데이터 저장: {output_file}")
print(f"  - 행: {df.shape[0]}, 컬럼: {df.shape[1]}")

# 12. 품질 검증
print("\n" + "=" * 60)
print("단계 12: 품질 검증")
print("=" * 60)

# null 값 확인
null_counts = df.isnull().sum()
print(f"✓ Null 값 확인:")
for col, count in null_counts.items():
    if count > 0:
        print(f"  {col}: {count}개")
    else:
        print(f"  {col}: 0개 (OK)")

# 샘플 데이터 비교
print(f"\n✓ 정제된 샘플 데이터 (상위 3행):")
print(df.head(3).to_string())

print("\n" + "=" * 60)
print("✓✓✓ 자동 교정 완료! ✓✓✓")
print("=" * 60)
print(f"\n생성 파일: {output_file}")
print("이제 두 데이터셋이 동일한 형식으로 정규화되었습니다.")

