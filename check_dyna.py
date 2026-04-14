import pandas as pd

dyna = pd.read_csv('raw_data/AQI_Chengdu/AQI_Chengdu.dyna')

print("=== entity_id的详细统计 ===")
print(dyna.groupby('entity_id').size())

print("\n=== entity_id的取值 ===")
print(f"最小值: {dyna['entity_id'].min()}")
print(f"最大值: {dyna['entity_id'].max()}")
print(f"唯一值数量: {dyna['entity_id'].nunique()}")
print(f"唯一值: {sorted(dyna['entity_id'].unique())}")

# 检查是否有缺失值
print(f"\n=== 缺失值检查 ===")
print(dyna.isnull().sum())

# 检查时间范围
print(f"\n=== 时间范围 ===")
print(f"最早时间: {dyna['time'].min()}")
print(f"最晚时间: {dyna['time'].max()}")
print(f"总记录数: {len(dyna)}")
