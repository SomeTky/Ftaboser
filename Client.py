import socket
from FileHandler import FileHandler
from pathlib import Path
import struct

class Client:
    def __init__(self, server_ip, server_port):
        self.file_handler = FileHandler()
        self.sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        self.server_ip = server_ip
        self.server_port = server_port
    
    def safe_recv(self, size):
        data = b''
        while len(data) < size:
            chunk = self.sock.recv(size - len(data))
            if not chunk:
                break
            data += chunk
        return data
        
    def main(self):
        status = True

        while status:
            print("send or receive?")    
            cmd = input()
            if cmd == 'exit':
                status = False
            elif cmd == 'send':
                file_name = input('Please input the file name:')
                self.sender(file_name)
            elif cmd == 'receive':
                self.receive()

    def sender(self, file_name):
        '''
        待传输的文件需要跟脚本放在同一目录下
        '''
        file_count = self.file_handler.split_file(Path(file_name))
        self.sock.connect((self.server_ip, self.server_port))
        # sender第一帧需要发送“1 文件块数”
        structed_data = struct.pack("!H H", 1, file_count)
        self.sock.send(structed_data)
        print(f'1 {file_count}')

        # 发送字符串数据需要先发送字节流长度再发送字节流数据
        # 再发送文件块之前先发送文件名，再发送文件块数
        b_file_name = file_name.encode('utf-8')
        self.sock.send(struct.pack('!H', len(b_file_name)))
        print(f'file_name_size: {len(b_file_name)}')
        self.sock.send(b_file_name)
        print(f"file_name: {file_name}")
        self.sock.send(struct.pack('!H', file_count))
        print(f'block_count: {file_count}')

        process_data = 0
        for block_name in sorted(Path('temp').iterdir(), key=lambda x : int(x.stem)):
            # 这里可能要检测一下是不是文件再发送
            # print(f"tky: {block_name.name}")
            with open(block_name, 'rb+') as file:
                # 先发文件名称再发文件
                b_block_name = block_name.name.encode('utf-8')
                byte_len = struct.pack('!H', len(b_block_name))
                self.sock.send(byte_len)
                self.sock.send(b_block_name)
                file_data = file.read()
                self.sock.send(file_data)
                process_data += 1
                print(f'{100 * process_data / file_count} %')
        print(f"{process_data} have been sent successfully")
        self.sock.close()

    def receive(self):
        self.sock.connect((self.server_ip, self.server_port))
        # 先给服务器说是receiver
        self.sock.send(struct.pack('!H H', 2, 0))
        # 获取文件名称和块数
        file_name_length = struct.unpack('!H', self.safe_recv(2))[0] # 读取文件名长度
        file_name = self.safe_recv(file_name_length).decode('utf-8') # 读取文件名
        block_count = struct.unpack('!H', self.safe_recv(2))[0]
        print(f"{file_name_length} was received")
        print(f"{block_count} block_count was received")

        # 创建临时文件夹
        self.file_handler.make_temp_dir()

        for i in range(block_count):
            # 先接收块名
            block_size = struct.unpack('!H', self.safe_recv(2))[0]
            block_name = self.safe_recv(block_size).decode('utf-8') # 获取文件名
            temp_file_name = Path('temp') / Path(block_name)
            # 再接收文件
            with open(temp_file_name, 'wb+') as file:
                data = self.safe_recv(self.file_handler.block_size)
                file.write(data)
            print(f"{((i + 1) / block_count) * 100}%")
        
        self.file_handler.merge_file(Path(file_name))
        self.sock.close()

        
if __name__ == '__main__':
    client = Client('10.189.32.55', 8592)
    client.main()

    


    

    



    

