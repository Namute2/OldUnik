import socket, os, sys

def set_keepalive(sock, after_idle_sec=30, interval_sec=10, max_fails=5):
    sock.setsockopt(socket.SOL_SOCKET, socket.SO_KEEPALIVE, 1)
    import sys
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
        print(f"[CLIENT] Ошибка отправки: {e}")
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
        print(f"[CLIENT] read_line exception: {e}")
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
        print(f"[CLIENT] read_exactly exception: {e}")
    return data

def connect_to_server(host, port):
    s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    s.settimeout(300)
    set_keepalive(s)
    s.connect((host, port))
    print("[CLIENT] Подключение к серверу установлено.")
    return s

def upload_file(conn, filename):
    if not os.path.exists(filename):
        print("[CLIENT] Файл не найден!")
        return
    filesize = os.path.getsize(filename)
    send_line(conn, f"UPLOAD {filename} {filesize}")
    response = read_line(conn).decode('utf-8').strip()
    if not response.startswith("OFFSET"):
        print("[CLIENT] Неожиданный ответ:", response)
        return
    offset = int(response.split()[1])
    print(f"[CLIENT] Докачка загрузки с offset {offset}")
    remaining = filesize - offset
    try:
        with open(filename, "rb") as f:
            f.seek(offset)
            while remaining > 0:
                chunk = f.read(4096)
                if not chunk:
                    break
                conn.sendall(chunk)
                remaining -= len(chunk)
    except Exception as e:
        print(f"[CLIENT] Загрузка прервана: {e}")
        print("[CLIENT] Попробуйте восстановить соединение и повторить команду.")
        return
    final_resp = read_line(conn).decode('utf-8').strip()
    print("[CLIENT]", final_resp)

def download_file(conn, filename, offset=None):
    if offset is None:
        if os.path.exists(filename):
            offset = os.path.getsize(filename)
        else:
            offset = 0
    send_line(conn, f"DOWNLOAD {filename} {offset}")
    response = read_line(conn).decode('utf-8').strip()
    if not response.startswith("FILESIZE"):
        print("[CLIENT] Ошибка:", response)
        return
    filesize = int(response.split()[1])
    print(f"[CLIENT] Загрузка файла '{filename}' (размер: {filesize} байт, начиная с offset {offset})")
    mode = "ab" if offset > 0 else "wb"
    try:
        with open(filename, mode) as f:
            remaining = filesize - offset
            while remaining > 0:
                chunk = read_exactly(conn, min(4096, remaining))
                if not chunk:
                    raise ConnectionError("Соединение прервано во время загрузки")
                f.write(chunk)
                remaining -= len(chunk)
    except Exception as e:
        print(f"[CLIENT] Загрузка прервана: {e}")
        print("[CLIENT] Файл сохранён до текущего момента. Для восстановления повторите DOWNLOAD без указания offset.")
        return
    print("[CLIENT] Загрузка завершена.")

def interactive_client():
    host = input("Введите IP сервера: ").strip()
    try:
        port = int(input("Введите порт сервера: ").strip())
    except ValueError:
        print("Неверный порт")
        return

    conn = None
    while True:
        try:
            if conn is None:
                conn = connect_to_server(host, port)
            cmd = input("Введите команду (ECHO, TIME, UPLOAD, DOWNLOAD, CLOSE): ").strip()
            if not cmd:
                continue
            parts = cmd.split()
            command = parts[0].upper()
            if command == "UPLOAD":
                if len(parts) < 2:
                    print("Usage: UPLOAD <filename>")
                    continue
                upload_file(conn, parts[1])
            elif command == "DOWNLOAD":
                if len(parts) < 2:
                    print("Usage: DOWNLOAD <filename> [offset]")
                    continue
                offset = int(parts[2]) if len(parts) >= 3 and parts[2].isdigit() else 0
                download_file(conn, parts[1], offset)
            else:
                send_line(conn, cmd)
                response = read_line(conn).decode('utf-8').strip()
                print("[CLIENT]", response)
                if command in ["CLOSE", "EXIT", "QUIT"]:
                    conn.close()
                    break
        except (ConnectionError, socket.timeout, socket.error) as e:
            print(f"[CLIENT] Соединение потеряно: {e}")
            if conn:
                conn.close()
            conn = None
            choice = input("Попытаться восстановить соединение? (y/n): ").strip().lower()
            if choice != 'y':
                break
            else:
                try:
                    conn = connect_to_server(host, port)
                except Exception as e:
                    print(f"[CLIENT] Не удалось восстановить соединение: {e}")
                    break
        except KeyboardInterrupt:
            print("\n[CLIENT] Завершение работы.")
            if conn:
                conn.close()
            break

if __name__ == '__main__':
    interactive_client()
