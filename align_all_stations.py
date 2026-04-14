import pandas as pd

dyna = pd.read_csv('raw_data/AQI_Chengdu/AQI_Chengdu.dyna')

print("原始数据统计:")
print(dyna.groupby('entity_id').size())

# 获取每个站点的完整时间列表
station_times = {}
for eid in dyna['entity_id'].unique():
    station_times[eid] = set(dyna[dyna['entity_id'] == eid]['time'].values)

# 找出所有站点共同拥有的时间戳
common_times = set.intersection(*station_times.values())
print(f"\n所有站点共有的时间戳数量: {len(common_times)}")

# 只保留共同时间戳的数据
dyna_aligned = dyna[dyna['time'].isin(common_times)].copy()

# 重新排序并生成ID
dyna_aligned = dyna_aligned.sort_values(['entity_id', 'time'])
dyna_aligned['dyna_id'] = range(len(dyna_aligned))

print("\n对齐后各站点数据量:")
counts = dyna_aligned.groupby('entity_id').size()
print(counts)

if counts.nunique() == 1:
    print(f"\n✓ 完美！所有站点数据量一致: {counts.iloc[0]} 条")
else:
    print("\n⚠️ 警告：数据量仍不一致！")
    print(counts.value_counts())

dyna_aligned.to_csv('raw_data/AQI_Chengdu/AQI_Chengdu.dyna', index=False)
print("\n已保存对齐后的数据")
