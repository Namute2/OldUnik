import socket
import os
import sys
import time
from datetime import datetime
from tqdm import tqdm

# Конфигурация
DEFAULT_CHUNK_SIZE = 4096  # Размер блока для передачи файлов
MAX_RETRIES = 3  # Максимальное количество попыток переподключения
RECONNECT_DELAY = 2  # Задержка между попытками подключения (в секундах)


class Color:
    """Класс для цветного вывода в консоль"""
    GREEN = '\033[92m'
    YELLOW = '\033[93m'
    RED = '\033[91m'
    BLUE = '\033[94m'
    CYAN = '\033[96m'
    END = '\033[0m'


def print_info(message):
    """Вывод информационного сообщения"""
    print(f"{Color.CYAN}[INFO]{Color.END} {message}")


def print_success(message):
    """Вывод сообщения об успехе"""
    print(f"{Color.GREEN}[SUCCESS]{Color.END} {message}")


def print_warning(message):
    """Вывод предупреждения"""
    print(f"{Color.YELLOW}[WARNING]{Color.END} {message}")


def print_error(message):
    """Вывод сообщения об ошибке"""
    print(f"{Color.RED}[ERROR]{Color.END} {message}")


def send_line(sock, msg):
    """Отправка строки с добавлением символа новой строки"""
    try:
        data = (msg + "\n").encode()
        sock.sendall(data)
    except Exception as e:
        print_error(f"Ошибка отправки данных: {e}")
        raise


def read_line(sock):
    """Чтение строки до символа новой строки"""
    try:
        data = b""
        while True:
            chunk = sock.recv(1)
            if not chunk:
                break
            data += chunk
            if data.endswith(b"\n"):
                break
        return data.decode().strip()
    except Exception as e:
        print_error(f"Ошибка чтения данных: {e}")
        raise


def connect_with_retry(server_ip, port):
    """Установка соединения с сервером с автоматическими повторами"""
    for attempt in range(1, MAX_RETRIES + 1):
        try:
            sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            sock.settimeout(10)
            print_info(f"Попытка подключения {attempt}/{MAX_RETRIES} к {server_ip}:{port}")
            sock.connect((server_ip, port))
            print_success("Подключение установлено")
            return sock
        except Exception as e:
            print_error(f"Ошибка подключения: {e}")
            if attempt < MAX_RETRIES:
                time.sleep(RECONNECT_DELAY)
    return None


def download_file(server_ip, port, filename, offset=0):
    """
    Загрузка файла с сервера с поддержкой докачки и проверкой целостности
    """
    try:
        sock = connect_with_retry(server_ip, port)
        if not sock:
            return False

        send_line(sock, f"DOWNLOAD {filename} {offset}")
        resp = read_line(sock)

        if not resp.startswith("FILESIZE"):
            print_error(f"Ошибка сервера: {resp}")
            sock.close()
            return False

        try:
            filesize = int(resp.split()[1])
        except ValueError:
            print_error("Неверный формат размера файла")
            sock.close()
            return False

        total_to_receive = filesize - offset
        if total_to_receive <= 0:
            print_info("Файл уже полностью загружен")
            sock.close()
            return True

        out_filename = "downloaded_" + os.path.basename(filename)
        print_info(f"Начало загрузки '{filename}' ({total_to_receive} байт) -> '{out_filename}'")

        try:
            mode = 'ab' if offset > 0 else 'wb'
            with open(out_filename, mode) as f, tqdm(
                    total=total_to_receive,
                    unit='B',
                    unit_scale=True,
                    unit_divisor=1024,
                    desc=f"{Color.BLUE}Загрузка {filename}{Color.END}",
                    bar_format='{l_bar}{bar}| {n_fmt}/{total_fmt} [{elapsed}<{remaining}]'
            ) as pbar:
                received = 0
                while received < total_to_receive:
                    chunk = sock.recv(min(DEFAULT_CHUNK_SIZE, total_to_receive - received))
                    if not chunk:
                        break
                    f.write(chunk)
                    received += len(chunk)
                    pbar.update(len(chunk))

            if received != total_to_receive:
                print_error(f"Неполная загрузка: {received}/{total_to_receive} байт")
                sock.close()
                return False

            print_success(f"Файл успешно сохранён как '{out_filename}'")
            final_msg = read_line(sock)
            if final_msg:
                print_info(f"Сервер: {final_msg}")
            sock.close()
            return True

        except IOError as e:
            print_error(f"Ошибка записи файла: {e}")
            sock.close()
            return False

    except Exception as e:
        print_error(f"Ошибка при загрузке файла: {e}")
        if 'sock' in locals():
            sock.close()
        return False


def upload_file(server_ip, port, filename):
    """
    Отправка файла на сервер с поддержкой докачки и проверкой целостности
    """
    if not os.path.exists(filename):
        print_error(f"Файл '{filename}' не найден")
        return False

    filesize = os.path.getsize(filename)
    print_info(f"Подготовка к отправке файла '{filename}' ({filesize} байт)")

    try:
        sock = connect_with_retry(server_ip, port)
        if not sock:
            return False

        send_line(sock, f"UPLOAD {os.path.basename(filename)} {filesize}")
        resp = read_line(sock)

        if not resp.startswith("OFFSET"):
            print_error(f"Ошибка сервера: {resp}")
            sock.close()
            return False

        try:
            offset = int(resp.split()[1])
        except ValueError:
            print_error("Неверный формат offset")
            sock.close()
            return False

        print_info(f"Начало отправки с offset {offset}")
        if offset >= filesize:
            print_info("Файл уже полностью отправлен")
            sock.close()
            return True

        try:
            with open(filename, "rb") as f, tqdm(
                    initial=offset,
                    total=filesize,
                    unit='B',
                    unit_scale=True,
                    unit_divisor=1024,
                    desc=f"{Color.BLUE}Отправка {filename}{Color.END}",
                    bar_format='{l_bar}{bar}| {n_fmt}/{total_fmt} [{elapsed}<{remaining}]'
            ) as pbar:
                f.seek(offset)
                sent = offset
                while sent < filesize:
                    chunk = f.read(DEFAULT_CHUNK_SIZE)
                    if not chunk:
                        break
                    sock.sendall(chunk)
                    sent += len(chunk)
                    pbar.update(len(chunk))

            if sent != filesize:
                print_error(f"Неполная отправка: {sent}/{filesize} байт")
                sock.close()
                return False

            print_success(f"Файл '{filename}' успешно отправлен")
            final_msg = read_line(sock)
            if final_msg:
                print_info(f"Сервер: {final_msg}")
            sock.close()
            return True

        except IOError as e:
            print_error(f"Ошибка чтения файла: {e}")
            sock.close()
            return False

    except Exception as e:
        print_error(f"Ошибка при отправке файла: {e}")
        if 'sock' in locals():
            sock.close()
        return False


def print_help():
    """Вывод справки по доступным командам"""
    print(f"\n{Color.CYAN}Доступные команды:{Color.END}")
    print(f"{Color.GREEN}  HELP             {Color.END}- Показать эту справку")
    print(f"{Color.GREEN}  ECHO <текст>     {Color.END}- Тест эхо-запроса")
    print(f"{Color.GREEN}  TIME             {Color.END}- Получить время сервера")
    print(f"{Color.GREEN}  UPLOAD <файл>    {Color.END}- Отправить файл на сервер")
    print(f"{Color.GREEN}  DOWNLOAD <файл>  {Color.END}- Получить файл с сервера")
    print(f"{Color.GREEN}  CLOSE|EXIT|QUIT  {Color.END}- Завершить работу")
    print(f"{Color.GREEN}  RECONNECT        {Color.END}- Переподключиться к серверу")


def interactive_client():
    """Интерактивный режим работы клиента"""
    print(f"{Color.BLUE}=== TCP File Transfer Client ==={Color.END}")

    try:
        server_ip = input("Введите IP сервера: ").strip() or "localhost"
        server_port = int(input("Введите порт сервера: ").strip() or "12345")
    except ValueError:
        print_error("Неверный формат порта")
        return

    print_help()

    while True:
        try:
            cmd = input(f"\n{Color.YELLOW}Команда>{Color.END} ").strip()
            if not cmd:
                continue

            parts = cmd.split()
            action = parts[0].upper()

            if action == "HELP":
                print_help()
            elif action == "DOWNLOAD":
                if len(parts) < 2:
                    print_error("Использование: DOWNLOAD <имя файла> [offset]")
                    continue
                offset = int(parts[2]) if len(parts) >= 3 and parts[2].isdigit() else 0
                download_file(server_ip, server_port, parts[1], offset)
            elif action == "UPLOAD":
                if len(parts) < 2:
                    print_error("Использование: UPLOAD <имя файла>")
                    continue
                upload_file(server_ip, server_port, parts[1])
            elif action in ["CLOSE", "EXIT", "QUIT"]:
                try:
                    sock = connect_with_retry(server_ip, server_port)
                    if sock:
                        send_line(sock, cmd)
                        resp = read_line(sock)
                        print_info(f"Сервер: {resp}")
                        sock.close()
                except Exception as e:
                    print_error(f"Ошибка: {e}")
                print_info("Завершение работы клиента")
                break
            elif action == "RECONNECT":
                print_info("Попытка переподключения...")
                sock = connect_with_retry(server_ip, server_port)
                if sock:
                    print_success("Переподключение успешно")
                    sock.close()
                else:
                    print_error("Не удалось переподключиться")
            else:
                try:
                    sock = connect_with_retry(server_ip, server_port)
                    if sock:
                        send_line(sock, cmd)
                        resp = read_line(sock)
                        print_info(f"Сервер: {resp}")
                        sock.close()
                except Exception as e:
                    print_error(f"Ошибка выполнения команды: {e}")

        except KeyboardInterrupt:
            print_info("\nДля выхода введите 'exit'")
            continue
        except Exception as e:
            print_error(f"Неожиданная ошибка: {e}")


if __name__ == "__main__":
    try:
        interactive_client()
    except Exception as e:
        print_error(f"Критическая ошибка: {e}")
        sys.exit(1)