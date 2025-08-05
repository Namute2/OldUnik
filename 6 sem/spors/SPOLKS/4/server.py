import socket, time, os, threading
from concurrent.futures import ThreadPoolExecutor

file_locks = {}
file_locks_lock = threading.Lock()

def get_file_lock(filename):
    with file_locks_lock:
        if filename not in file_locks:
            file_locks[filename] = threading.Lock()
        return file_locks[filename]

def send_line(conn, msg):
    conn.sendall((msg+"\n").encode())

def read_line(conn):
    data = b""
    while True:
        ch = conn.recv(1)
        if not ch: break
        data += ch
        if data.endswith(b"\n"):
            break
    return data.decode().strip()

def read_exactly(conn, n):
    data = b""
    while len(data) < n:
        chunk = conn.recv(n - len(data))
        if not chunk: break
        data += chunk
    return data

def handle_echo(conn, parts):
    send_line(conn, " ".join(parts[1:]))

def handle_time(conn):
    send_line(conn, time.ctime())

def handle_upload(conn, parts):
    if len(parts) < 3:
        send_line(conn, "ERROR: Usage: UPLOAD filename filesize")
        return
    filename = parts[1]
    try:
        filesize = int(parts[2])
    except:
        send_line(conn, "ERROR: Invalid filesize")
        return
    lock = get_file_lock(filename)
    with lock:
        offset = os.path.getsize(filename) if os.path.exists(filename) else 0
        if offset > filesize: offset = 0
        send_line(conn, f"OFFSET {offset}")
        remaining = filesize - offset
        start = time.perf_counter()
        with open(filename, "ab") as f:
            while remaining > 0:
                chunk = read_exactly(conn, min(4096, remaining))
                if not chunk: break
                f.write(chunk)
                remaining -= len(chunk)
        elapsed = time.perf_counter() - start
        bitrate = (filesize - offset) / elapsed if elapsed>0 else 0
        send_line(conn, f"UPLOAD SUCCESS, bitrate: {bitrate:.2f} B/s")

def handle_download(conn, parts):
    if len(parts) < 2:
        send_line(conn, "ERROR: Usage: DOWNLOAD filename [offset]")
        return
    filename = parts[1]
    offset = int(parts[2]) if len(parts)>=3 and parts[2].isdigit() else 0
    if not os.path.exists(filename):
        send_line(conn, "ERROR: File not found")
        return
    lock = get_file_lock(filename)
    with lock:
        filesize = os.path.getsize(filename)
        if offset > filesize: offset = filesize
        send_line(conn, f"FILESIZE {filesize}")
        start = time.perf_counter()
        with open(filename, "rb") as f:
            f.seek(offset)
            while True:
                chunk = f.read(4096)
                if not chunk: break
                conn.sendall(chunk)
        elapsed = time.perf_counter() - start
        bitrate = (filesize - offset) / elapsed if elapsed>0 else 0
        send_line(conn, f"DOWNLOAD SUCCESS, bitrate: {bitrate:.2f} B/s")

def handle_client(conn, addr):
    print(f"[DEBUG] Connection from {addr}")
    conn.settimeout(300)
    try:
        while True:
            line = read_line(conn)
            if not line: break
            parts = line.split()
            cmd = parts[0].upper()
            if cmd == "ECHO":
                handle_echo(conn, parts)
            elif cmd == "TIME":
                handle_time(conn)
            elif cmd == "UPLOAD":
                handle_upload(conn, parts)
            elif cmd == "DOWNLOAD":
                handle_download(conn, parts)
            elif cmd in ["CLOSE", "EXIT", "QUIT"]:
                send_line(conn, "Connection closed.")
                break
            else:
                send_line(conn, "ERROR: Unknown command")
    except Exception as e:
        print(f"[DEBUG] Exception from {addr}: {e}")
    finally:
        conn.close()
        print(f"[DEBUG] Connection with {addr} closed.")

def main():
    HOST, PORT = '', 12345
    server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    server.bind((HOST, PORT))
    server.listen(5)
    print(f"[SERVER] TCP Server listening on port {PORT}")
    # Пул потоков: Nmin (начальное) и Nmax (максимальное)
    Nmin, Nmax = 3, 10
    with ThreadPoolExecutor(max_workers=Nmax) as pool:
        while True:
            try:
                conn, addr = server.accept()
                pool.submit(handle_client, conn, addr)
            except KeyboardInterrupt:
                break
            except Exception as e:
                print(f"[DEBUG] Accept error: {e}")
    server.close()

if __name__ == '__main__':
    main()
