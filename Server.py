import socket
import queue
import threading
import struct

class Server:
    def __init__(self):
        self.file_pool = None
        self.threading_pool = []

        self.main_sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        self.main_sock.bind(('', 8592))
        self.main_sock.listen(2) # 最多只能支持两个终端文件传输

        
    def server_start(self):
        '''
        使用这个方法初始化并启动服务端
        '''
        self.file_pool = queue.Queue()
        self.threading_pool = []

        for _ in range(2):
            client_socket, client_addr = self.main_sock.accept()
            t = threading.Thread(target=self.net_handler, args=(client_socket, ))
            self.threading_pool.append(t)
            t.start()



    def net_handler(self, client_socket):
        # 首先先接收下消息，判断是发送者还是接收者
        flag, count = struct.unpack('!H H', client_socket.recv(4))
        
        if flag == 1:
            self.sender_handler(self.file_pool, client_socket, count)
        else:
            self.receiver_handler(self.file_pool, client_socket, count)

    @staticmethod
    def sender_handler(file_pool, client_socket, file_count):
        # 第一帧接收文件名和文件块数量
        b_length = client_socket.recv(2)
        file_pool.put(b_length) # 长度数据先放进去
        length = struct.unpack('!H', b_length)[0]
        file_pool.put(client_socket.recv(length))
        file_pool.put(client_socket.recv(2)) # 文件块数加进去
    
        # 接收文件
        for _ in range(file_count):
            # 先接收文件名
            b_length = client_socket.recv(2)
            length = struct.unpack('!H', b_length)[0]
            file_pool.put(b_length) # 块名长度放进去
            file_pool.put(client_socket.recv(length)) # 读取块名并把块名放进去
            # 再接收文件块
            file_pool.put(client_socket.recv(1024 * 1024))

        client_socket.close()

    @staticmethod
    def receiver_handler(file_pool, client_socket, file_count):
        for _ in range((file_count + 1) * 3):
            data = file_pool.get()
            client_socket.send(data)
        client_socket.close()
        

if __name__ == '__main__':
    server = Server()
    server.server_start()
    

        
    