# https://github.com/pugaojing1120/lab3-udp
import socket, struct, sys, time

s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
s.settimeout(2)
dest = ('127.0.0.1', 9000)
filename = sys.argv[1] if len(sys.argv) > 1 else 'test_L1.txt'

with open(filename, 'rb') as f:
    data = f.read()
blocks = [data[i:i+1024] for i in range(0, len(data), 1024)]
total = len(blocks)

# 0号块当头块，放文件名和总块数
head = struct.pack('!I', 0) + filename.encode() + b'|' + str(total).encode()
sent = acks = retry = 0
t0 = time.time()

while True:
    s.sendto(head, dest)
    sent += 1
    try:
        ack, _ = s.recvfrom(1024)
        if struct.unpack('!I', ack[:4])[0] == 0:
            acks += 1
            break
    except socket.timeout:
        retry += 1

for seq in range(1, total + 1):
    pkt = struct.pack('!I', seq) + blocks[seq-1]
    while True:
        s.sendto(pkt, dest)
        sent += 1
        try:
            ack, _ = s.recvfrom(1024)
            if struct.unpack('!I', ack[:4])[0] == seq:
                acks += 1
                break
        except socket.timeout:
            retry += 1
    print('块', seq, '已确认')

print('发送次数', sent, 'ACK数', acks, '重传次数', retry, '用时', round(time.time()-t0, 2), '秒')
