"""
온라인 판매 데이터 탐색적 데이터 분석 (EDA)
정규화 완료된 데이터를 기반으로 4가지 분석 목표 수행
"""

import pandas as pd
import numpy as np
from datetime import datetime
import warnings
warnings.filterwarnings('ignore')

print("=" * 80)
print("온라인 판매 데이터 탐색적 데이터 분석 (EDA)")
print("=" * 80)

# 1. 데이터 로드 및 기본 확인
print("\n[1단계] 데이터 로드 및 기본 정보")
print("-" * 80)

df = pd.read_excel('online_sales_advanced_normalized_v2.xlsx')

print(f"✓ 데이터 로드 완료: {df.shape[0]:,}행 × {df.shape[1]} 컬럼")
print(f"\n기본 정보:")
print(f"  분석 기간: {df['주문일자'].min().date()} ~ {df['주문일자'].max().date()}")
print(f"  고객 수: {df['고객ID'].nunique():,}명")
print(f"  총 매출액: {df['구매금액'].sum():,}원")
print(f"  평균 구매액: {df['구매금액'].mean():,.0f}원")

print(f"\n데이터 타입 및 Null값:")
print(df.info())

print(f"\n기술통계:")
print(df.describe())

# 2. 연도별, 카테고리별, 지역별 매출 요약
print("\n" + "=" * 80)
print("[2단계] 연도별, 카테고리별, 지역별 매출 요약")
print("=" * 80)

# 연도 추출
df['연도'] = df['주문일자'].dt.year
df['월'] = df['주문일자'].dt.month
df['년월'] = df['주문일자'].dt.to_period('M')

# 2-1. 연도별 매출
print("\n2-1. 연도별 매출")
print("-" * 80)
yearly_sales = df.groupby('연도').agg({
    '구매금액': ['sum', 'count', 'mean'],
    '고객ID': 'nunique'
}).round(0)
yearly_sales.columns = ['총매출', '주문건수', '평균구매액', '고객수']
print(yearly_sales)

# 월별 추이 (년도별)
print("\n2-2. 월별 매출 추이")
print("-" * 80)
monthly_sales = df.groupby('년월')['구매금액'].agg(['sum', 'count', 'mean']).round(0)
monthly_sales.columns = ['총매출', '주문건수', '평균구매액']
print(monthly_sales)

# 2-3. 카테고리별 매출
print("\n2-3. 카테고리별 매출")
print("-" * 80)
category_sales = df.groupby('상품카테고리').agg({
    '구매금액': ['sum', 'count', 'mean', 'min', 'max'],
    '고객ID': 'nunique'
}).round(0)
category_sales.columns = ['총매출', '주문건수', '평균구매액', '최소값', '최대값', '고객수']
category_sales = category_sales.sort_values('총매출', ascending=False)
print(category_sales)

print("\n카테고리별 순위:")
for rank, (cat, row) in enumerate(category_sales.iterrows(), 1):
    print(f"  {rank}위: {cat:12} {row['총매출']:>12,.0f}원 ({int(row['주문건수']):>5}건, {row['고객수']:>5.0f}명)")

# 2-4. 지역별 매출
print("\n2-4. 지역별 매출")
print("-" * 80)
region_sales = df.groupby('지역').agg({
    '구매금액': ['sum', 'count', 'mean'],
    '고객ID': 'nunique'
}).round(0)
region_sales.columns = ['총매출', '주문건수', '평균구매액', '고객수']
region_sales = region_sales.sort_values('총매출', ascending=False)
print(region_sales)

print("\n지역별 순위:")
for rank, (region, row) in enumerate(region_sales.iterrows(), 1):
    print(f"  {rank:2}위: {region:12} {row['총매출']:>12,.0f}원 ({int(row['주문건수']):>5}건, {row['고객수']:>5.0f}명)")

# 3. 방문경로별 재구매율 계산
print("\n" + "=" * 80)
print("[3단계] 방문경로별 재구매율 계산")
print("=" * 80)

channel_stats = df.groupby('방문경로').agg({
    '구매금액': ['sum', 'count', 'mean'],
    '재구매여부': lambda x: (x == 'Y').sum(),
    '고객ID': 'nunique'
}).round(2)

channel_stats.columns = ['총매출', '주문건수', '평균구매액', '재구매건수', '고객수']

# 재구매율 계산
channel_stats['재구매율(%)'] = (
    channel_stats['재구매건수'] / channel_stats['주문건수'] * 100
).round(2)

channel_stats = channel_stats.sort_values('총매출', ascending=False)

print("\n방문경로별 성과:")
print(channel_stats)

print("\n방문경로별 상세 분석:")
for channel in sorted(df['방문경로'].unique()):
    channel_df = df[df['방문경로'] == channel]
    total_sales = channel_df['구매금액'].sum()
    order_count = len(channel_df)
    rebuy_count = (channel_df['재구매여부'] == 'Y').sum()
    rebuy_rate = rebuy_count / order_count * 100
    avg_amount = channel_df['구매금액'].mean()
    
    print(f"\n  {channel}:")
    print(f"    매출: {total_sales:>12,.0f}원 | 주문: {order_count:>5}건 | 평균: {avg_amount:>10,.0f}원")
    print(f"    재구매: {rebuy_count:>5}건 ({rebuy_rate:>5.1f}%) | 고객: {channel_df['고객ID'].nunique():>5}명")

# 4. 매출 상위 1% 고객 및 이상치 탐지
print("\n" + "=" * 80)
print("[4단계] 매출 상위 1% 고객 및 이상치 탐지")
print("=" * 80)

# 고객별 매출액 합계
customer_sales = df.groupby('고객ID').agg({
    '구매금액': ['sum', 'count', 'mean'],
    '재구매여부': lambda x: (x == 'Y').sum()
}).round(0)

customer_sales.columns = ['총매출', '구매횟수', '평균구매액', '재구매횟수']
customer_sales = customer_sales.sort_values('총매출', ascending=False)

# 상위 1% 고객 (VIP 고객)
top_1_percent = int(len(customer_sales) * 0.01)
top_customers = customer_sales.head(top_1_percent)

print(f"\n4-1. 상위 1% 고객 (VIP 고객, {top_1_percent}명)")
print("-" * 80)
print(f"  조건: 매출액 상위 {top_1_percent}명 (전체 {len(customer_sales):,}명 중)")
print(f"\n  상위 1% 고객 통계:")
print(f"    총 매출액: {top_customers['총매출'].sum():,.0f}원")
print(f"    평균 매출: {top_customers['총매출'].mean():,.0f}원")
print(f"    전체 대비 비율: {top_customers['총매출'].sum() / df['구매금액'].sum() * 100:.1f}%")
print(f"\n  상위 1% 고객 샘플 (상위 10명):")
for rank, (cust_id, row) in enumerate(top_customers.head(10).iterrows(), 1):
    print(f"    {rank:2}위: {cust_id} - {row['총매출']:>10,.0f}원 ({int(row['구매횟수'])}회, {int(row['재구매횟수'])}회 재구매)")

# 이상치 탐지 (IQR 방법)
print(f"\n4-2. 이상치 탐지 (IQR 방법)")
print("-" * 80)

Q1 = customer_sales['총매출'].quantile(0.25)
Q3 = customer_sales['총매출'].quantile(0.75)
IQR = Q3 - Q1
lower_bound = Q1 - 1.5 * IQR
upper_bound = Q3 + 1.5 * IQR

print(f"  Q1 (25%): {Q1:,.0f}원")
print(f"  Q3 (75%): {Q3:,.0f}원")
print(f"  IQR: {IQR:,.0f}원")
print(f"  상한: {upper_bound:,.0f}원")
print(f"  하한: {lower_bound:,.0f}원")

# 상한 이상치 (매출이 많은 고객)
upper_outliers = customer_sales[customer_sales['총매출'] > upper_bound]
print(f"\n  상한 이상치 (매출이 많은 고객): {len(upper_outliers)}명")
if len(upper_outliers) > 0:
    print(f"    매출 범위: {upper_outliers['총매출'].min():,.0f} ~ {upper_outliers['총매출'].max():,.0f}원")
    print(f"    평균 매출: {upper_outliers['총매출'].mean():,.0f}원")
    print(f"    상위 5명:")
    for rank, (cust_id, row) in enumerate(upper_outliers.head(5).iterrows(), 1):
        print(f"      {rank}. {cust_id} - {row['총매출']:>10,.0f}원")

# 하한 이상치 (매출이 적은 고객)
lower_outliers = customer_sales[customer_sales['총매출'] < lower_bound]
print(f"\n  하한 이상치 (매출이 적은 고객): {len(lower_outliers)}명")
if len(lower_outliers) > 0:
    print(f"    매출 범위: {lower_outliers['총매출'].min():,.0f} ~ {lower_outliers['총매출'].max():,.0f}원")
    print(f"    평균 매출: {lower_outliers['총매출'].mean():,.0f}원")

# 구매액 단일 거래의 이상치
print(f"\n4-3. 단일 거래 이상치 탐지")
print("-" * 80)

single_order_Q1 = df['구매금액'].quantile(0.25)
single_order_Q3 = df['구매금액'].quantile(0.75)
single_order_IQR = single_order_Q3 - single_order_Q1
single_order_upper = single_order_Q3 + 1.5 * single_order_IQR

high_value_orders = df[df['구매금액'] > single_order_upper]

print(f"  기준 (Q3 + 1.5×IQR): {single_order_upper:,.0f}원 이상")
print(f"  이상치 거래: {len(high_value_orders)}건 ({len(high_value_orders)/len(df)*100:.1f}%)")
if len(high_value_orders) > 0:
    print(f"  금액 범위: {high_value_orders['구매금액'].min():,}원 ~ {high_value_orders['구매금액'].max():,}원")
    print(f"  평균: {high_value_orders['구매금액'].mean():,.0f}원")
    print(f"\n  상위 10건:")
    for rank, row in enumerate(high_value_orders.nlargest(10, '구매금액').iterrows(), 1):
        idx, data = row
        print(f"    {rank:2}. {data['고객ID']} | {data['주문일자']} | {data['상품카테고리']:8} | {data['구매금액']:>10,}원 | {data['방문경로']}")

# 5. 2023년 대비 2024년 매출 증감률 계산
print("\n" + "=" * 80)
print("[5단계] 2023년 대비 2024년 매출 증감률 분석")
print("=" * 80)

# 연도별 분석
data_2023 = df[df['연도'] == 2023]
data_2024 = df[df['연도'] == 2024]

print(f"\n5-1. 연도별 기본 통계")
print("-" * 80)

years_comparison = pd.DataFrame({
    '2023년': {
        '총매출': data_2023['구매금액'].sum(),
        '주문건수': len(data_2023),
        '고객수': data_2023['고객ID'].nunique(),
        '평균구매액': data_2023['구매금액'].mean(),
        '재구매율': (data_2023['재구매여부'] == 'Y').sum() / len(data_2023) * 100
    },
    '2024년': {
        '총매출': data_2024['구매금액'].sum(),
        '주문건수': len(data_2024),
        '고객수': data_2024['고객ID'].nunique(),
        '평균구매액': data_2024['구매금액'].mean(),
        '재구매율': (data_2024['재구매여부'] == 'Y').sum() / len(data_2024) * 100
    }
})
years_comparison = years_comparison.T

print(years_comparison.round(2))

# 증감률 계산
print(f"\n5-2. 증감률 계산")
print("-" * 80)

growth_rate = {
    '총매출': ((data_2024['구매금액'].sum() - data_2023['구매금액'].sum()) / data_2023['구매금액'].sum() * 100),
    '주문건수': ((len(data_2024) - len(data_2023)) / len(data_2023) * 100),
    '고객수': ((data_2024['고객ID'].nunique() - data_2023['고객ID'].nunique()) / data_2023['고객ID'].nunique() * 100),
    '평균구매액': ((data_2024['구매금액'].mean() - data_2023['구매금액'].mean()) / data_2023['구매금액'].mean() * 100),
    '재구매율': ((data_2024['재구매여부'] == 'Y').sum() / len(data_2024) * 100) - \
               ((data_2023['재구매여부'] == 'Y').sum() / len(data_2023) * 100)
}

for metric, rate in growth_rate.items():
    symbol = "📈" if rate > 0 else "📉"
    print(f"  {symbol} {metric:12}: {rate:>7.2f}%")

# 월별 증감 추이
print(f"\n5-3. 월별 증감 추이")
print("-" * 80)

monthly_comparison = df.groupby(['연도', '월'])['구매금액'].agg(['sum', 'count']).round(0)
monthly_comparison.columns = ['총매출', '주문건수']

print("\n  월별 매출 비교:")
print("  월  | 2023년 매출      | 2024년 매출      | 증감액        | 증감률")
print("  " + "-" * 65)

for month in range(1, 13):
    sales_2023 = monthly_comparison.loc[(2023, month), '총매출'] if (2023, month) in monthly_comparison.index else 0
    sales_2024 = monthly_comparison.loc[(2024, month), '총매출'] if (2024, month) in monthly_comparison.index else 0
    
    if sales_2023 > 0:
        growth = sales_2024 - sales_2023
        growth_pct = growth / sales_2023 * 100
        symbol = "📈" if growth > 0 else "📉" if growth < 0 else "➡️"
        print(f"  {month:2}월 | {sales_2023:>15,.0f} | {sales_2024:>15,.0f} | {growth:>13,.0f} | {growth_pct:>6.1f}% {symbol}")

# 카테고리별 연도 비교
print(f"\n5-4. 카테고리별 연도 비교")
print("-" * 80)

category_comparison = df.groupby(['연도', '상품카테고리'])['구매금액'].sum().unstack()
print(category_comparison.round(0))

if 2023 in category_comparison.index and 2024 in category_comparison.index:
    print("\n  카테고리별 증감률:")
    for category in category_comparison.columns:
        sales_2023 = category_comparison.loc[2023, category]
        sales_2024 = category_comparison.loc[2024, category]
        growth_pct = (sales_2024 - sales_2023) / sales_2023 * 100
        symbol = "📈" if growth_pct > 0 else "📉"
        print(f"    {symbol} {category:12}: {growth_pct:>7.2f}%")

# 6. 최종 요약 및 인사이트
print("\n" + "=" * 80)
print("[6단계] 최종 요약 및 인사이트")
print("=" * 80)

insights = f"""
📊 주요 발견사항:

1. 매출 현황
   • 총 매출액: {df['구매금액'].sum():,}원
   • 총 주문건수: {len(df):,}건
   • 총 고객수: {df['고객ID'].nunique():,}명
   • 평균 구매액: {df['구매금액'].mean():,.0f}원

2. 성장 추이 (2023년 대비 2024년)
   • 매출 성장률: {growth_rate['총매출']:.2f}%
   • 주문 성장률: {growth_rate['주문건수']:.2f}%
   • 고객 성장률: {growth_rate['고객수']:.2f}%

3. 채널 성과 (방문경로별)
   • 최고 성과: {channel_stats.index[0]} ({channel_stats.iloc[0]['총매출']:,.0f}원, {channel_stats.iloc[0]['재구매율(%)']:.1f}% 재구매율)
   • 가장 높은 재구매율: {channel_stats['재구매율(%)'].idxmax()} ({channel_stats['재구매율(%)'].max():.1f}%)

4. 상품 성과 (카테고리별)
   • 최고 매출: {category_sales.index[0]} ({category_sales.iloc[0]['총매출']:,.0f}원)
   • 평균 구매액 최고: {category_sales['평균구매액'].idxmax()} ({category_sales['평균구매액'].max():,.0f}원)

5. 지역 성과
   • 최고 매출 지역: {region_sales.index[0]} ({region_sales.iloc[0]['총매출']:,.0f}원)
   • 상위 3지역 매출: {region_sales['총매출'].head(3).sum():,.0f}원 (전체의 {region_sales['총매출'].head(3).sum()/df['구매금액'].sum()*100:.1f}%)

6. 고객 세분화
   • 상위 1% VIP 고객: {len(top_customers)}명 (전체 매출의 {top_customers['총매출'].sum()/df['구매금액'].sum()*100:.1f}%)
   • 고가 거래 (이상치): {len(high_value_orders)}건

🎯 권장 사항:
   1. {channel_stats.index[0]} 채널에 마케팅 예산 집중
   2. {category_sales.index[0]} 카테고리 신상품 개발
   3. VIP 고객 대상 충성도 프로그램 수립
   4. {region_sales.index[0]} 지역 사업 확대 검토
"""

print(insights)

print("\n" + "=" * 80)
print("✅ EDA 분석 완료")
print("=" * 80)

