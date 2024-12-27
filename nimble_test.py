import nimble_tools


run = nimble_tools.Nimble("10.50.66.21", "admin", 'jb$CE8w7azgCwC9R')
# print(run.get_volume_detail())
# print(run.get_disk_detail())
print(run.get_disk_state("2c19ff34959cbee3d00001000000000b0000000100"))
# print(run.get_volume_write_iops_avg_5min("06706f76b70604e3b0000000000000000000000014"))
# print(run.get_volume_read_iops_avg_5min("06706f76b70604e3b0000000000000000000000014"))
# print(run.get_volume_write_latency_avg_5min("06706f76b70604e3b0000000000000000000000014"))
# print(run.get_volume_read_latency_avg_5min("06706f76b70604e3b0000000000000000000000014"))
# print(run.get_volume_write_throughput_avg_5min("06706f76b70604e3b0000000000000000000000014"))
# print(run.get_volume_read_throughput_avg_5min("06706f76b70604e3b0000000000000000000000014"))
# print(run.get_volume_state("06706f76b70604e3b0000000000000000000000014"))
# print(run.get_groups_total_size())
# print(run.get_groups_use_size())
# print(run.delete_token())
