import socket, time, os, sys

def set_keepalive(sock, after_idle_sec=30, interval_sec=10, max_fails=5):

    sock.setsockopt(socket.SOL_SOCKET, socket.SO_KEEPALIVE, 1)
    if sys.platform.startswith("linux"):
        sock.setsockopt(socket.IPPROTO_TCP, socket.TCP_KEEPIDLE, after_idle_sec)
        sock.setsockopt(socket.IPPROTO_TCP, socket.TCP_KEEPINTVL, interval_sec)
        sock.setsockopt(socket.IPPROTO_TCP, socket.TCP_KEEPCNT, max_fails)
    elif sys.platform.startswith("win"):

        pass

def send_line(conn, msg):
    try:
        conn.sendall((msg+"\n").encode('utf-8'))
    except Exception as e:
        print(f"[SERVER] Ошибка при отправке: {e}")

def read_line(conn):
    data = b""
    try:
        while True:
            chunk = conn.recv(1)
            if not chunk:
                break
            data += chunk
            if data.endswith(b"\n"):
                break
    except Exception as e:
        print(f"[SERVER] read_line exception: {e}")
    return data

def read_exactly(conn, n):
    data = b""
    try:
        while len(data) < n:
            chunk = conn.recv(n - len(data))
            if not chunk:
                break
            data += chunk
    except Exception as e:
        print(f"[SERVER] read_exactly exception: {e}")
    return data

def handle_echo(conn, parts):
    send_line(conn, " ".join(parts[1:]))

def handle_time(conn):
    send_line(conn, time.ctime())

def handle_upload(conn, parts):
    if len(parts) < 3:
        send_line(conn, "ERROR: Usage: UPLOAD <filename> <filesize>")
        return
    filename = parts[1]
    try:
        filesize = int(parts[2])
    except ValueError:
        send_line(conn, "ERROR: filesize must be an integer")
        return

    offset = os.path.getsize(filename) if os.path.exists(filename) else 0
    if offset > filesize:
        offset = 0
    send_line(conn, f"OFFSET {offset}")
    remaining = filesize - offset

    print(f"[SERVER] Начало приема файла '{filename}' с offset {offset}")
    start_time = time.perf_counter()
    try:
        with open(filename, "ab") as f:
            while remaining > 0:
                chunk = read_exactly(conn, min(4096, remaining))
                if not chunk:
                    raise ConnectionError("Соединение прервано во время загрузки")
                f.write(chunk)
                remaining -= len(chunk)
    except Exception as e:
        print(f"[SERVER] Прерван прием файла '{filename}': {e}")
        return
    elapsed = time.perf_counter() - start_time
    bitrate = (filesize - offset) / elapsed if elapsed > 0 else 0
    send_line(conn, f"UPLOAD SUCCESS, bitrate: {bitrate:.2f} bytes/sec")
    print(f"[SERVER] Загружен файл '{filename}' от offset {offset} на скорости {bitrate:.2f} B/s")

def handle_download(conn, parts):
    if len(parts) < 2:
        send_line(conn, "ERROR: Usage: DOWNLOAD <filename> [offset]")
        return
    filename = parts[1]
    offset = int(parts[2]) if len(parts) >= 3 and parts[2].isdigit() else 0
    if not os.path.exists(filename):
        send_line(conn, "ERROR: File does not exist.")
        return
    filesize = os.path.getsize(filename)
    if offset > filesize:
        offset = filesize
    send_line(conn, f"FILESIZE {filesize}")
    print(f"[SERVER] Начало отправки файла '{filename}' с offset {offset}")
    start_time = time.perf_counter()
    try:
        with open(filename, "rb") as f:
            f.seek(offset)
            while True:
                chunk = f.read(4096)
                if not chunk:
                    break
                conn.sendall(chunk)
    except Exception as e:
        print(f"[SERVER] Прерван вывод файла '{filename}': {e}")
        return
    elapsed = time.perf_counter() - start_time
    bitrate = (filesize - offset) / elapsed if elapsed > 0 else 0
    print(f"[SERVER] Отправлен файл '{filename}' от offset {offset} на скорости {bitrate:.2f} B/s")

def handle_client(conn, addr):
    print(f"[SERVER] Подключение от {addr}")
    conn.settimeout(300)
    set_keepalive(conn) 
    try:
        while True:
            line = read_line(conn)
            if not line:
                print(f"[SERVER] Клиент {addr} разорвал соединение.")
                break
            command_line = line.decode('utf-8').strip()
            if not command_line:
                continue
            print(f"[SERVER] Получено от {addr}: {command_line}")
            parts = command_line.split()
            cmd = parts[0].upper()
            if cmd == "ECHO":
                handle_echo(conn, parts)
            elif cmd == "TIME":
                handle_time(conn)
            elif cmd in ["CLOSE", "EXIT", "QUIT"]:
                send_line(conn, "Connection closed.")
                break
            elif cmd == "UPLOAD":
                handle_upload(conn, parts)
            elif cmd == "DOWNLOAD":
                handle_download(conn, parts)
            else:
                send_line(conn, "ERROR: Unknown command")
    except Exception as e:
        print(f"[SERVER] Exception с {addr}: {e}")
    finally:
        conn.close()
        print(f"[SERVER] Соединение с {addr} закрыто.")

def main():
    HOST = ''
    PORT = 9000
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        s.bind((HOST, PORT))
        s.listen(5)
        print(f"[SERVER] TCP-сервер слушает порт {PORT}")
        while True:
            conn, addr = s.accept()
            handle_client(conn, addr)

if __name__ == '__main__':
    main()
