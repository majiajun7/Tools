cabinet = {"10.12.8.10": ["ActivePower.1qf10",
"ActivePower.2qf10"],
           "10.12.5.249": ["ActivePower.1qf24",
"ActivePower.1qf25",
"ActivePower.1qf26",
"ActivePower.1qf27",
"ActivePower.1qf33",
"ActivePower.2qf24",
"ActivePower.2qf25",
"ActivePower.2qf26",
"ActivePower.2qf27",
"ActivePower.2qf33"],
           "10.12.5.252": ["ActivePower.1qf11",
"ActivePower.1qf12",
"ActivePower.1qf15",
"ActivePower.1qf23",
"ActivePower.2qf6",
"ActivePower.2qf25",
"ActivePower.2qf26",
"ActivePower.2qf29"],
           "10.12.8.51": ["ActivePower.1qf6",
"ActivePower.2qf6"],
           "10.12.8.19": ["ActivePower.1qf11",
"ActivePower.1qf12",
"ActivePower.2qf11",
"ActivePower.2qf12"]

            }

output_str = ""
for key in cabinet.keys():
    for item in cabinet[key]:
        print("+ last(/%s/%s)" % (key, item), end="")
