import pandas as pd

# 读取所有文件
geo = pd.read_csv('raw_data/AQI_Chengdu/AQI_Chengdu.geo')
rel = pd.read_csv('raw_data/AQI_Chengdu/AQI_Chengdu.rel')
dyna = pd.read_csv('raw_data/AQI_Chengdu/AQI_Chengdu.dyna')

print(f"处理前 - geo: {len(geo)}, rel: {len(rel)}, dyna: {len(dyna)}")
print(f"dyna中的entity_id: {sorted(dyna['entity_id'].unique())}")

# 确保所有entity_id都在geo中
valid_ids = set(geo['geo_id'].values)
print(f"\nValid IDs from geo: {sorted(valid_ids)}")

# 过滤dyna，只保留有效的entity_id
dyna_clean = dyna[dyna['entity_id'].isin(valid_ids)].copy()
print(f"\n过滤后dyna记录数: {len(dyna)} -> {len(dyna_clean)}")

# 检查每个entity_id的数据量
entity_counts = dyna_clean.groupby('entity_id').size()
print(f"\n每个entity_id的记录数:")
print(entity_counts)

if entity_counts.nunique() > 1:
    print("\n⚠️ 警告：不同entity_id的数据量不一致！")
    print(entity_counts.value_counts())

# 保存清理后的文件
dyna_clean['dyna_id'] = range(len(dyna_clean))
dyna_clean.to_csv('raw_data/AQI_Chengdu/AQI_Chengdu.dyna', index=False)
print("\n✓ 已保存清理后的dyna文件")
