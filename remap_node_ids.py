import pandas as pd

# 原始ID到新ID的映射（跳过6后重新编号）
old_to_new = {
    1: 1, 2: 2, 3: 3, 4: 4, 5: 5,
    7: 6, 8: 7, 9: 8, 10: 9, 11: 10, 12: 11, 13: 12
}

# 1. 重新映射 geo 文件
geo = pd.read_csv('raw_data/AQI_Chengdu/AQI_Chengdu.geo')
geo['geo_id'] = geo['geo_id'].map(old_to_new)
geo.to_csv('raw_data/AQI_Chengdu/AQI_Chengdu.geo', index=False)
print("✓ geo文件已重新映射")

# 2. 重新映射 rel 文件
rel = pd.read_csv('raw_data/AQI_Chengdu/AQI_Chengdu.rel')
rel['origin_id'] = rel['origin_id'].map(old_to_new)
rel['destination_id'] = rel['destination_id'].map(old_to_new)
# 重新生成rel_id
rel['rel_id'] = range(1, len(rel) + 1)
rel.to_csv('raw_data/AQI_Chengdu/AQI_Chengdu.rel', index=False)
print("✓ rel文件已重新映射")

# 3. 重新映射 dyna 文件
dyna = pd.read_csv('raw_data/AQI_Chengdu/AQI_Chengdu.dyna')
dyna['entity_id'] = dyna['entity_id'].map(old_to_new)
# 重新生成dyna_id
dyna['dyna_id'] = range(len(dyna))
dyna.to_csv('raw_data/AQI_Chengdu/AQI_Chengdu.dyna', index=False)
print("✓ dyna文件已重新映射")

print("\n验证结果：")
print(f"geo节点数: {len(geo)}")
print(f"geo节点ID范围: {geo['geo_id'].min()}-{geo['geo_id'].max()}")
print(f"dyna唯一entity_id: {sorted(dyna['entity_id'].unique())}")
print(f"rel唯一节点ID: {sorted(set(rel['origin_id'].unique()) | set(rel['destination_id'].unique()))}")
