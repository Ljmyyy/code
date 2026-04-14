import pandas as pd

# 读取文件
geo = pd.read_csv('raw_data/AQI_Chengdu/AQI_Chengdu.geo')
rel = pd.read_csv('raw_data/AQI_Chengdu/AQI_Chengdu.rel')
dyna = pd.read_csv('raw_data/AQI_Chengdu/AQI_Chengdu.dyna')

print("删除entity_id=10（数据量不足）")

# 删除entity_id=10
geo = geo[geo['geo_id'] != 10].copy()
rel = rel[(rel['origin_id'] != 10) & (rel['destination_id'] != 10)].copy()
dyna = dyna[dyna['entity_id'] != 10].copy()

# 重新映射ID为1-11
old_to_new = {1:1, 2:2, 3:3, 4:4, 5:5, 6:6, 7:7, 8:8, 9:9, 11:10, 12:11}

geo['geo_id'] = geo['geo_id'].map(old_to_new)
rel['origin_id'] = rel['origin_id'].map(old_to_new)
rel['destination_id'] = rel['destination_id'].map(old_to_new)
dyna['entity_id'] = dyna['entity_id'].map(old_to_new)

# 重新生成ID
geo.reset_index(drop=True, inplace=True)
rel['rel_id'] = range(1, len(rel) + 1)
dyna['dyna_id'] = range(len(dyna))

# 保存
geo.to_csv('raw_data/AQI_Chengdu/AQI_Chengdu.geo', index=False)
rel.to_csv('raw_data/AQI_Chengdu/AQI_Chengdu.rel', index=False)
dyna.to_csv('raw_data/AQI_Chengdu/AQI_Chengdu.dyna', index=False)

print(f"\n✓ 处理完成！")
print(f"geo: {len(geo)} 个站点")
print(f"dyna: {len(dyna)} 条记录")
print(f"每个站点的数据量:\n{dyna.groupby('entity_id').size()}")
