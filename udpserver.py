# https://github.com/pugaojing1120/lab3-udp
import socket, struct

s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
s.bind(('127.0.0.1', 9001))
seen = set()
total = None
f = None

while True:
    data, addr = s.recvfrom(65535)
    seq = struct.unpack('!I', data[:4])[0]
    s.sendto(struct.pack('!I', seq), addr)
    if seq == 0:
        name, n = data[4:].decode().split('|')
        total = int(n)
        f = open('recv_' + name, 'wb')
        print('开始接收', name, '共', total, '块')
        continue
    if seq in seen:
        print('重复块', seq, '跳过')
        continue
    seen.add(seq)
    # 按块号定位，重复块和乱序都不会写错位置
    f.seek((seq - 1) * 1024)
    f.write(data[4:])
    print('收到块', seq)
    if len(seen) == total:
        f.close()
        print('接收完成')
        break
