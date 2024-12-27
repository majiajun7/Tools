front = 'zone "'
back = '''" IN {
        type forward;
        forwarders {
            172.16.0.4;
            114.114.114.114;
            223.5.5.5;
        };
};
'''
file = open('haiwai.txt', 'r').read()
for i in file.split('\n'):
    text = front + i + back
    print(text)