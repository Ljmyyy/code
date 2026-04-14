import pandas as pd
import os

# 路径配置
data_path = 'raw_data/AQI_Chengdu/AQI_Chengdu.dyna'

print(f"正在读取: {data_path}")
# 读取数据
df = pd.read_csv(data_path)

# 转换时间列
df['time'] = pd.to_datetime(df['time'])

# 1. 去重：如果有完全重复的行（时间、地点都一样），只保留一条
df = df.drop_duplicates(subset=['time', 'entity_id'])

# 2. 找出时间范围
min_time = df['time'].min()
max_time = df['time'].max()
print(f"时间范围: {min_time} 到 {max_time}")

# 生成完整的每小时时间序列
full_time_index = pd.date_range(start=min_time, end=max_time, freq='h')

# 3. 按 entity_id 分组处理
repaired_dfs = []
# 获取所有唯一的 entity_id
entities = df['entity_id'].unique()

print(f"检测到 {len(entities)} 个监测点，开始逐个修复时间序列...")

for entity in entities:
    # 取出该站点的数据
    sub_df = df[df['entity_id'] == entity].copy()
    
    # 设置时间为索引
    sub_df = sub_df.set_index('time')
    
    # 【关键】重新索引到完整的时间表，缺失值填补 (ffill: 前向填充)
    # limit=None 表示可以连续填充，如果不想填充太远的可以设置 limit
    sub_df_reindexed = sub_df.reindex(full_time_index).ffill()
    
    # 如果开头就是缺失的（没法向前填充），那就向后填充 (bfill)
    sub_df_reindexed = sub_df_reindexed.bfill()
    
    # 还原索引和列
    sub_df_reindexed.index.name = 'time'
    sub_df_reindexed = sub_df_reindexed.reset_index()
    
    # 确保 entity_id 没丢
    sub_df_reindexed['entity_id'] = entity
    # 确保 type 没丢 (假设 type 都是一样的，取第一个值)
    sub_df_reindexed['type'] = sub_df['type'].iloc[0] if not sub_df['type'].empty else 'state'
    
    repaired_dfs.append(sub_df_reindexed)

# 4. 合并所有站点的数据
final_df = pd.concat(repaired_dfs)

# 5. 重新生成 dyna_id
final_df = final_df.sort_values(['time', 'entity_id'])
final_df = final_df.reset_index(drop=True)
final_df['dyna_id'] = final_df.index

# 6. 整理列顺序 (保持 LibCity 格式)
cols = ['dyna_id', 'type', 'time', 'entity_id', 'AQI']
# 如果有其他列，保留它们
for c in final_df.columns:
    if c not in cols:
        cols.append(c)
final_df = final_df[cols]

# 7. 覆盖保存
final_df.to_csv(data_path, index=False)

print(f"修复完成！现在的总行数: {len(final_df)}")
print(f"数据已保存回: {data_path}")
print("前5行预览：")
print(final_df.head())

