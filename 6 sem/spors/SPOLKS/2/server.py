import socket, struct, select, time, sys, os

HEADER_FORMAT = "!I?"         # 4-байтовый номер пакета и 1-байтовый флаг (True, если пакет последний)
HEADER_SIZE = struct.calcsize(HEADER_FORMAT)
PACKET_SIZE = 1024            # размер полезной нагрузки
TIMEOUT = 0.5                 # время ожидания ACK (сек)
WINDOW_SIZE = 20             # увеличенный размер скользящего окна для ускорения передачи

def send_response(sock, addr, msg):
    sock.sendto((msg+"\n").encode(), addr)

def handle_echo(sock, addr, parts):
    message = " ".join(parts[1:]) if len(parts) > 1 else ""
    send_response(sock, addr, message)

def handle_time(sock, addr):
    send_response(sock, addr, time.ctime())

def handle_upload(sock, addr, filename, offset=0):
    try:
        f = open(filename, "ab" if offset > 0 else "wb")
    except Exception as e:
        print("Ошибка открытия файла для записи:", e)
        send_response(sock, addr, f"ERROR: {e}")
        return
    expected_seq = offset // PACKET_SIZE
    total_bytes = offset
    start_time = time.time()
    sock.settimeout(2)
    while True:
        try:
            packet, client_addr = sock.recvfrom(HEADER_SIZE+PACKET_SIZE)
        except socket.timeout:
            break
        if client_addr != addr:
            continue
        if len(packet) < HEADER_SIZE:
            continue
        seq, is_last = struct.unpack(HEADER_FORMAT, packet[:HEADER_SIZE])
        data = packet[HEADER_SIZE:]
        if seq < expected_seq:
            ack = struct.pack("!I", seq)
            sock.sendto(ack, addr)
            continue
        if seq == expected_seq:
            f.write(data)
            total_bytes += len(data)
            expected_seq += 1
        ack = struct.pack("!I", seq)
        sock.sendto(ack, addr)
        if is_last:
            break
    f.close()
    duration = time.time() - start_time
    bitrate = total_bytes / duration if duration > 0 else 0
    print(f"Файл '{filename}' получен: {total_bytes} байт за {duration:.2f} с, скорость {bitrate:.2f} B/s")
    send_response(sock, addr, f"UPLOAD SUCCESS: {total_bytes} байт получено.")

def handle_download(sock, addr, filename, offset=0):
    if not os.path.exists(filename):
        send_response(sock, addr, "ERROR: File not found")
        return
    file_size = os.path.getsize(filename)
    if offset > file_size:
        offset = file_size
    send_response(sock, addr, f"OK {file_size}")
    try:
        f = open(filename, "rb")
    except Exception as e:
        print("Ошибка открытия файла для чтения:", e)
        send_response(sock, addr, f"ERROR: {e}")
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
    total_bytes = file_size - offset
    start_time = time.time()
    base = 0
    next_seq = 0
    acked = {}
    sock.setblocking(0)
    while base < len(packets):
        while next_seq < base + WINDOW_SIZE and next_seq < len(packets):
            seq, is_last, data = packets[next_seq]
            header = struct.pack(HEADER_FORMAT, seq, is_last)
            sock.sendto(header+data, addr)
            next_seq += 1
        ready = select.select([sock], [], [], TIMEOUT)[0]
        if ready:
            ack_packet, client_addr = sock.recvfrom(4)
            if client_addr != addr:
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
    send_response(sock, addr, f"DOWNLOAD SUCCESS: {total_bytes} байт отправлено.")

def run_udp_server(port=9000):
    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    sock.bind(('', port))
    print("UDP-сервер запущен на порту", port)
    while True:
        try:
            data, addr = sock.recvfrom(4096)
        except Exception as e:
            continue
        command_line = data.decode().strip()
        print(f"Получена команда от {addr}: {command_line}")
        parts = command_line.split()
        if not parts:
            send_response(sock, addr, "ERROR: Empty command")
            continue
        cmd = parts[0].upper()
        if cmd == "ECHO":
            handle_echo(sock, addr, parts)
        elif cmd == "TIME":
            handle_time(sock, addr)
        elif cmd == "UPLOAD":
            if len(parts) < 2:
                send_response(sock, addr, "ERROR: UPLOAD требует указания имени файла")
                continue
            filename = parts[1]
            offset = os.path.getsize(filename) if os.path.exists(filename) else 0
            send_response(sock, addr, f"OFFSET {offset}")
            handle_upload(sock, addr, filename, offset)
        elif cmd == "DOWNLOAD":
            if len(parts) < 2:
                send_response(sock, addr, "ERROR: DOWNLOAD требует указания имени файла")
                continue
            filename = parts[1]
            offset = int(parts[2]) if len(parts) >= 3 and parts[2].isdigit() else 0
            handle_download(sock, addr, filename, offset)
        else:
            send_response(sock, addr, "ERROR: Unknown command")

if __name__ == "__main__":
    port = int(sys.argv[1]) if len(sys.argv) > 1 else 9000
    run_udp_server(port)
