import socket, struct, select, time, sys, os

HEADER_FORMAT = "!I?"           # 4-байтовый номер пакета и 1-байтовый флаг (True, если пакет последний)
HEADER_SIZE = struct.calcsize(HEADER_FORMAT)
PACKET_SIZE = 1024              # размер полезной нагрузки
TIMEOUT = 0.5                   # время ожидания ACK (сек)
WINDOW_SIZE = 20                # увеличенный размер скользящего окна для ускорения передачи

def flush_socket(sock):
    sock.setblocking(0)
    try:
        while True:
            sock.recv(4096)
    except BlockingIOError:
        pass
    except Exception:
        pass
    sock.setblocking(1)

def send_command(sock, server_addr, command):
    flush_socket(sock)
    sock.settimeout(2)
    sock.sendto((command+"\n").encode(), server_addr)
    data, _ = sock.recvfrom(4096)
    return data.decode('utf-8', errors='replace').strip()

def upload_file(sock, server_addr, filename):
    if not os.path.exists(filename):
        print("Файл не найден")
        return
    response = send_command(sock, server_addr, f"UPLOAD {os.path.basename(filename)}")
    if not response.startswith("OFFSET"):
        print("Ошибка сервера:", response)
        return
    parts = response.split()
    try:
        offset = int(parts[1])
    except (IndexError, ValueError):
        offset = 0
    print(f"Начинаем загрузку файла '{filename}' с offset {offset}")
    try:
        f = open(filename, "rb")
    except Exception as e:
        print("Ошибка открытия файла:", e)
        return
    f.seek(offset)
    packets = []
    seq = offset // PACKET_SIZE
    while True:
        chunk = f.read(PACKET_SIZE)
        if not chunk:
            break
        packets.append((seq, False, chunk))
        seq += 1
    if packets:
        last_seq, _, last_data = packets[-1]
        packets[-1] = (last_seq, True, last_data)
    total_bytes = os.path.getsize(filename) - offset
    start_time = time.time()
    base = 0
    next_seq = 0
    acked = {}
    sock.setblocking(0)
    while base < len(packets):
        while next_seq < base + WINDOW_SIZE and next_seq < len(packets):
            seq, is_last, data = packets[next_seq]
            header = struct.pack(HEADER_FORMAT, seq, is_last)
            sock.sendto(header + data, server_addr)
            next_seq += 1
        ready = select.select([sock], [], [], TIMEOUT)[0]
        if ready:
            try:
                ack_packet, _ = sock.recvfrom(4)
            except Exception:
                continue
            if len(ack_packet) != 4:
                continue
            ack_seq = struct.unpack("!I", ack_packet)[0]
            acked[ack_seq] = True
            if base < len(packets) and ack_seq == packets[base][0]:
                while base < len(packets) and packets[base][0] in acked:
                    base += 1
        else:
            next_seq = base
    duration = time.time() - start_time
    bitrate = total_bytes / duration if duration > 0 else 0
    print(f"Файл '{filename}' отправлен: {total_bytes} байт за {duration:.2f} с, скорость {bitrate:.2f} B/s")
    f.close()
    try:
        sock.settimeout(2)
        final_msg, _ = sock.recvfrom(4096)
        print(final_msg.decode().strip())
    except socket.timeout:
        pass
    flush_socket(sock)

def download_file(sock, server_addr, filename):
    local_filename = "downloaded_" + filename
    while True:
        offset = os.path.getsize(local_filename) if os.path.exists(local_filename) else 0
        if offset:
            print(f"Продолжаем загрузку файла '{filename}' с offset {offset}")
        else:
            print(f"Начинаем загрузку файла '{filename}'")
            
        command = f"DOWNLOAD {filename} {offset}"
        response = send_command(sock, server_addr, command)
        if response.startswith("ERROR"):
            print("Ошибка сервера:", response)
            return
        parts = response.split()
        if parts[0] != "OK" or len(parts) < 2:
            print("Неожиданный ответ сервера:", response)
            return
        try:
            total_file_size = int(parts[1])
        except Exception as e:
            print("Не удалось определить размер файла:", e)
            return
        
        try:
            f = open(local_filename, "ab" if offset > 0 else "wb")
        except Exception as e:
            print("Ошибка открытия файла для записи:", e)
            return

        expected_seq = offset // PACKET_SIZE
        downloaded_bytes = offset
        sock.settimeout(2)
        consecutive_timeouts = 0
        MAX_TIMEOUTS = 3
        completed = False

        last_update_time = time.time()
        while True:
            try:
                packet, _ = sock.recvfrom(HEADER_SIZE + PACKET_SIZE)
                consecutive_timeouts = 0
            except socket.timeout:
                consecutive_timeouts += 1
                if consecutive_timeouts >= MAX_TIMEOUTS:
                    print("Нет ответа от сервера, попытка восстановления соединения...")
                    break
                continue
            if len(packet) < HEADER_SIZE:
                continue
            seq, is_last = struct.unpack(HEADER_FORMAT, packet[:HEADER_SIZE])
            data = packet[HEADER_SIZE:]
            if seq == expected_seq:
                f.write(data)
                downloaded_bytes += len(data)
                expected_seq += 1
                current_time = time.time()
                if current_time - last_update_time >= 1:
                    percent = (downloaded_bytes / total_file_size) * 100
                    print(f"Скачано: {downloaded_bytes} из {total_file_size} байт ({percent:.2f}%)")
                    last_update_time = current_time
            ack = struct.pack("!I", seq)
            sock.sendto(ack, server_addr)
            if is_last:
                completed = True
                break
        f.close()

        if completed:
            print(f"Файл '{filename}' успешно загружен. Размер: {os.path.getsize(local_filename)} байт.")
            break
        else:
            print("Попытка восстановления загрузки...")
            time.sleep(2)

def interactive_client():
    server_ip = input("Введите IP сервера: ").strip()
    server_port = int(input("Введите порт сервера: ").strip())
    server_addr = (server_ip, server_port)
    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    sock.settimeout(2)
    print("UDP клиент запущен. Введите команды (ECHO, TIME, UPLOAD, DOWNLOAD, EXIT).")
    while True:
        cmd = input("Команда> ").strip()
        if not cmd:
            continue
        parts = cmd.split()
        action = parts[0].upper()
        if action == "UPLOAD":
            if len(parts) < 2:
                print("Usage: UPLOAD <filename>")
                continue
            upload_file(sock, server_addr, parts[1])
        elif action == "DOWNLOAD":
            if len(parts) < 2:
                print("Usage: DOWNLOAD <filename>")
                continue
            download_file(sock, server_addr, parts[1])
        elif action in ["EXIT", "QUIT", "CLOSE"]:
            print("Выход из клиента.")
            break
        else:
            try:
                response = send_command(sock, server_addr, cmd)
                print("Ответ сервера:", response)
            except socket.timeout:
                print("Ошибка: истекло время ожидания ответа сервера.")
    sock.close()

if __name__ == "__main__":
    interactive_client()
