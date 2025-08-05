import select, socket, time, os

CHUNK_SIZE = 4096

class ClientSession:
    def __init__(self, sock, addr):
        self.sock = sock
        self.addr = addr
        self.fd = sock.fileno()  
        self.in_buffer = b""
        self.out_buffer = b""
        self.state = "command"  
        self.file = None
        self.filename = ""
        self.filesize = 0
        self.transferred = 0
        print(f"[DEBUG] Создана сессия для {addr}, fd={self.fd}")

    def fileno(self):
        return self.fd

    def close(self):
        print(f"[DEBUG] Закрытие соединения с {self.addr}")
        try:
            self.sock.close()
        except Exception as e:
            print(f"[DEBUG] Ошибка закрытия сокета: {e}")
        if self.file:
            try:
                self.file.close()
            except Exception as e:
                print(f"[DEBUG] Ошибка закрытия файла: {e}")

    def send_line(self, msg):
        message = msg + "\n"
        self.out_buffer += message.encode()
        print(f"[DEBUG] Отправка '{msg}' клиенту {self.addr}")

    def process_commands(self):
        while b"\n" in self.in_buffer and self.state == "command":
            line, self.in_buffer = self.in_buffer.split(b"\n", 1)
            cmd_line = line.decode().strip()
            print(f"[DEBUG] Получена команда от {self.addr}: {cmd_line}")
            if not cmd_line:
                continue
            parts = cmd_line.split()
            cmd = parts[0].upper()
            if cmd == "ECHO":
                self.send_line(" ".join(parts[1:]))
            elif cmd == "TIME":
                self.send_line(time.ctime())
            elif cmd == "UPLOAD" and len(parts) >= 3:
                self.filename = parts[1]
                try:
                    self.filesize = int(parts[2])
                except ValueError:
                    self.send_line("ERROR: Invalid filesize")
                    continue
                offset = os.path.getsize(self.filename) if os.path.exists(self.filename) else 0
                if offset > self.filesize:
                    offset = 0
                self.send_line(f"OFFSET {offset}")
                try:
                    self.file = open(self.filename, "ab")
                except Exception as e:
                    self.send_line(f"ERROR: {e}")
                    print(f"[DEBUG] Ошибка открытия файла для записи: {e}")
                    continue
                self.transferred = offset
                self.state = "upload"
                print(f"[DEBUG] Режим UPLOAD для файла {self.filename}, размер {self.filesize}, offset {offset}")
            elif cmd == "DOWNLOAD" and len(parts) >= 2:
                self.filename = parts[1]
                offset = int(parts[2]) if len(parts) >= 3 and parts[2].isdigit() else 0
                if not os.path.exists(self.filename):
                    self.send_line("ERROR: File not found")
                    print(f"[DEBUG] Файл {self.filename} не найден")
                    continue
                filesize = os.path.getsize(self.filename)
                if offset > filesize:
                    offset = filesize
                self.send_line(f"FILESIZE {filesize}")
                try:
                    self.file = open(self.filename, "rb")
                    self.file.seek(offset)
                except Exception as e:
                    self.send_line(f"ERROR: {e}")
                    print(f"[DEBUG] Ошибка открытия файла для чтения: {e}")
                    continue
                self.state = "download"
                print(f"[DEBUG] Режим DOWNLOAD для файла {self.filename}, отправка с offset {offset}")
            elif cmd in ["CLOSE", "EXIT", "QUIT"]:
                self.send_line("Connection closed")
                self.state = "closing"
                print(f"[DEBUG] Команда закрытия от {self.addr}")
            else:
                self.send_line("ERROR: Unknown command")
                print(f"[DEBUG] Неизвестная команда от {self.addr}: {cmd_line}")

    def handle_upload(self):
        needed = self.filesize - self.transferred
        if needed <= 0:
            return
        data = self.in_buffer[:needed]
        self.in_buffer = self.in_buffer[len(data):]
        if self.file:
            self.file.write(data)
        self.transferred += len(data)
        print(f"[DEBUG] UPLOAD {self.addr}: получено {self.transferred}/{self.filesize} байт")
        if self.transferred >= self.filesize:
            self.file.close()
            self.file = None
            self.send_line(f"UPLOAD SUCCESS: {self.transferred} bytes received")
            self.state = "command"
            print(f"[DEBUG] UPLOAD завершён для {self.addr}")

    def handle_download(self):
        if self.file:
            chunk = self.file.read(CHUNK_SIZE)
            if chunk:
                self.out_buffer += chunk
                print(f"[DEBUG] DOWNLOAD {self.addr}: отправлено {len(chunk)} байт")
            else:
                self.file.close()
                self.file = None
                self.send_line("DOWNLOAD SUCCESS")
                self.state = "command"
                print(f"[DEBUG] DOWNLOAD завершён для {self.addr}")
        else:
            print(f"[DEBUG] handle_download вызван, но файл уже закрыт для {self.addr}")

def run_server(host='', port=12345):
    listen_sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    listen_sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    listen_sock.bind((host, port))
    listen_sock.listen(5)
    listen_sock.setblocking(False)
    print(f"[SERVER] TCP Server listening on port {port}")

    sessions = {} 

    while True:
        for session in sessions.values():
            if session.state == "download" and not session.out_buffer:
                session.handle_download()

        rlist = [listen_sock] + [s.sock for s in sessions.values()]
        wlist = [s.sock for s in sessions.values() if s.out_buffer]
        try:
            readable, writable, _ = select.select(rlist, wlist, [], 1)
        except Exception as e:
            print(f"[DEBUG] Ошибка select: {e}")
            continue

        for sock in readable:
            if sock is listen_sock:
                try:
                    client, addr = listen_sock.accept()
                    client.setblocking(False)
                    session = ClientSession(client, addr)
                    sessions[session.fd] = session
                    print(f"[DEBUG] Новое подключение от {addr}")
                except Exception as e:
                    print(f"[DEBUG] Ошибка accept: {e}")
                    continue
            else:
                key = sock.fileno()
                session = None
                for s in sessions.values():
                    if s.sock == sock:
                        session = s
                        break
                if session is None:
                    continue
                try:
                    data = sock.recv(CHUNK_SIZE)
                    if not data:
                        print(f"[DEBUG] Соединение закрыто клиентом {session.addr}")
                        session.close()
                        if session.fd in sessions:
                            del sessions[session.fd]
                        continue
                    session.in_buffer += data
                    if session.state == "command":
                        session.process_commands()
                    elif session.state == "upload":
                        session.handle_upload()
                except Exception as e:
                    print(f"[DEBUG] Ошибка recv от {session.addr}: {e}")
                    session.close()
                    if session.fd in sessions:
                        del sessions[session.fd]

        for sock in writable:
            key = sock.fileno()
            session = None
            for s in sessions.values():
                if s.sock == sock:
                    session = s
                    break
            if session is None:
                continue
            try:
                sent = sock.send(session.out_buffer)
                session.out_buffer = session.out_buffer[sent:]
            except Exception as e:
                print(f"[DEBUG] Ошибка send клиенту {session.addr}: {e}")
                session.close()
                if session.fd in sessions:
                    del sessions[session.fd]

        for key in list(sessions.keys()):
            if sessions[key].state == "closing" and not sessions[key].out_buffer:
                sessions[key].close()
                del sessions[key]

if __name__ == "__main__":
    run_server()
