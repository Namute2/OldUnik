import socket
import os
import sys
import time
from tqdm import tqdm


class Color:
    """Класс для цветного вывода"""
    GREEN = '\033[92m'
    YELLOW = '\033[93m'
    RED = '\033[91m'
    BLUE = '\033[94m'
    CYAN = '\033[96m'
    PURPLE = '\033[95m'
    END = '\033[0m'


def color_print(color, tag, message):
    """Цветной вывод сообщения"""
    print(f"{color}[{tag}]{Color.END} {message}")


class TCPClient:
    def __init__(self):
        self.sock = None
        self.server_ip = None
        self.server_port = None
        self.connected = False
        self.chunk_size = 4096
        self.max_retries = 3
        self.timeout = 5

    def connect(self, server_ip, server_port):
        """Установка соединения с сервером"""
        self.server_ip = server_ip
        self.server_port = server_port
        for attempt in range(1, self.max_retries + 1):
            try:
                self.sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
                self.sock.settimeout(self.timeout)
                color_print(Color.BLUE, "Попытка подключения",
                            f"{attempt}/{self.max_retries} к {server_ip}:{server_port}...")
                self.sock.connect((server_ip, server_port))
                self.connected = True
                color_print(Color.GREEN, "Успешно", "Подключение установлено")
                return True
            except Exception as e:
                color_print(Color.RED, "Ошибка", f"Не удалось подключиться: {e}")
                if attempt < self.max_retries:
                    time.sleep(1)
        return False

    def disconnect(self):
        """Закрытие соединения"""
        if self.connected:
            try:
                self.sock.close()
                self.connected = False
                color_print(Color.BLUE, "Инфо", "Соединение закрыто")
            except Exception as e:
                color_print(Color.RED, "Ошибка", f"При закрытии соединения: {e}")

    def send_line(self, msg):
        """Отправка строки"""
        try:
            data = (msg + "\n").encode()
            self.sock.sendall(data)
        except Exception as e:
            color_print(Color.RED, "Ошибка", f"При отправке данных: {e}")
            raise

    def read_line(self):
        """Чтение строки"""
        try:
            data = b""
            while True:
                chunk = self.sock.recv(1)
                if not chunk:
                    break
                data += chunk
                if data.endswith(b"\n"):
                    break
            return data.decode().strip()
        except Exception as e:
            color_print(Color.RED, "Ошибка", f"При чтении данных: {e}")
            raise

    def download_file(self, filename, offset=0):
        """Загрузка файла с сервера"""
        if not self.connected:
            color_print(Color.RED, "Ошибка", "Нет подключения к серверу")
            return False

        try:
            self.send_line(f"DOWNLOAD {filename} {offset}")
            resp = self.read_line()

            if not resp.startswith("FILESIZE"):
                color_print(Color.RED, "Ошибка", f"Сервер вернул: {resp}")
                return False

            try:
                filesize = int(resp.split()[1])
            except ValueError:
                color_print(Color.RED, "Ошибка", "Некорректный размер файла")
                return False

            total_to_receive = filesize - offset
            if total_to_receive <= 0:
                color_print(Color.BLUE, "Инфо", "Файл уже полностью загружен")
                return True

            out_filename = f"downloaded_{os.path.basename(filename)}"
            color_print(Color.CYAN, "Инфо",
                        f"Начало загрузки '{filename}' ({total_to_receive} байт)")

            try:
                mode = 'ab' if offset > 0 else 'wb'
                with open(out_filename, mode) as f, tqdm(
                        total=total_to_receive,
                        unit='B',
                        unit_scale=True,
                        unit_divisor=1024,
                        desc=f"{Color.PURPLE}Загрузка {filename}{Color.END}",
                        bar_format='{l_bar}{bar}| {n_fmt}/{total_fmt} [{elapsed}<{remaining}]'
                ) as pbar:
                    received = 0
                    while received < total_to_receive:
                        chunk = self.sock.recv(min(self.chunk_size, total_to_receive - received))
                        if not chunk:
                            break
                        f.write(chunk)
                        received += len(chunk)
                        pbar.update(len(chunk))

                if received != total_to_receive:
                    color_print(Color.RED, "Ошибка",
                                f"Загружено {received} из {total_to_receive} байт")
                    return False

                color_print(Color.GREEN, "Успех", f"Файл сохранён как '{out_filename}'")
                final_msg = self.read_line()
                if final_msg:
                    color_print(Color.CYAN, "Сервер", final_msg)
                return True

            except IOError as e:
                color_print(Color.RED, "Ошибка", f"При записи файла: {e}")
                return False

        except Exception as e:
            color_print(Color.RED, "Ошибка", f"При загрузке файла: {e}")
            return False

    def upload_file(self, filename):
        """Отправка файла на сервер"""
        if not self.connected:
            color_print(Color.RED, "Ошибка", "Нет подключения к серверу")
            return False

        if not os.path.exists(filename):
            color_print(Color.RED, "Ошибка", f"Файл '{filename}' не найден")
            return False

        filesize = os.path.getsize(filename)
        color_print(Color.CYAN, "Инфо",
                    f"Подготовка к отправке файла '{filename}' ({filesize} байт)")

        try:
            self.send_line(f"UPLOAD {os.path.basename(filename)} {filesize}")
            resp = self.read_line()

            if not resp.startswith("OFFSET"):
                color_print(Color.RED, "Ошибка", f"Сервер вернул: {resp}")
                return False

            try:
                offset = int(resp.split()[1])
            except ValueError:
                color_print(Color.RED, "Ошибка", "Некорректное смещение")
                return False

            color_print(Color.CYAN, "Инфо", f"Начинаем отправку с позиции {offset}")
            if offset >= filesize:
                color_print(Color.BLUE, "Инфо", "Файл уже полностью отправлен")
                return True

            try:
                with open(filename, "rb") as f, tqdm(
                        initial=offset,
                        total=filesize,
                        unit='B',
                        unit_scale=True,
                        unit_divisor=1024,
                        desc=f"{Color.PURPLE}Отправка {filename}{Color.END}",
                        bar_format='{l_bar}{bar}| {n_fmt}/{total_fmt} [{elapsed}<{remaining}]'
                ) as pbar:
                    f.seek(offset)
                    sent = offset
                    while sent < filesize:
                        chunk = f.read(self.chunk_size)
                        if not chunk:
                            break
                        self.sock.sendall(chunk)
                        sent += len(chunk)
                        pbar.update(len(chunk))

                if sent != filesize:
                    color_print(Color.RED, "Ошибка",
                                f"Отправлено {sent} из {filesize} байт")
                    return False

                color_print(Color.GREEN, "Успех", "Файл успешно отправлен")
                final_msg = self.read_line()
                if final_msg:
                    color_print(Color.CYAN, "Сервер", final_msg)
                return True

            except IOError as e:
                color_print(Color.RED, "Ошибка", f"При чтении файла: {e}")
                return False

        except Exception as e:
            color_print(Color.RED, "Ошибка", f"При отправке файла: {e}")
            return False

    def send_command(self, cmd):
        """Отправка команды серверу"""
        if not self.connected:
            color_print(Color.RED, "Ошибка", "Нет подключения к серверу")
            return None

        try:
            self.send_line(cmd)
            return self.read_line()
        except Exception as e:
            color_print(Color.RED, "Ошибка", f"При выполнении команды: {e}")
            return None


def print_help():
    """Вывод справки"""
    print(f"\n{Color.CYAN}Доступные команды:{Color.END}")
    print(f"{Color.GREEN}  connect <IP> <PORT>{Color.END} - Подключиться к серверу")
    print(f"{Color.GREEN}  download <файл> [offset]{Color.END} - Загрузить файл")
    print(f"{Color.GREEN}  upload <файл>{Color.END} - Отправить файл")
    print(f"{Color.GREEN}  echo <текст>{Color.END} - Эхо-запрос")
    print(f"{Color.GREEN}  time{Color.END} - Получить время сервера")
    print(f"{Color.GREEN}  disconnect{Color.END} - Отключиться от сервера")
    print(f"{Color.GREEN}  exit{Color.END} - Выйти из программы")
    print(f"{Color.GREEN}  help{Color.END} - Показать эту справку")


def main():
    client = TCPClient()
    print(f"{Color.PURPLE}=== TCP File Transfer Client ==={Color.END}")
    print_help()

    while True:
        try:
            cmd = input(f"\n{Color.YELLOW}> {Color.END}").strip()
            if not cmd:
                continue

            parts = cmd.split()
            action = parts[0].lower()

            if action == "connect":
                if len(parts) < 3:
                    color_print(Color.RED, "Ошибка", "Используйте: connect <IP> <PORT>")
                    continue
                try:
                    port = int(parts[2])
                    client.connect(parts[1], port)
                except ValueError:
                    color_print(Color.RED, "Ошибка", "Некорректный порт")

            elif action == "download":
                if not client.connected:
                    color_print(Color.RED, "Ошибка", "Сначала подключитесь к серверу")
                    continue
                if len(parts) < 2:
                    color_print(Color.RED, "Ошибка", "Используйте: download <файл> [offset]")
                    continue
                offset = int(parts[2]) if len(parts) >= 3 and parts[2].isdigit() else 0
                client.download_file(parts[1], offset)

            elif action == "upload":
                if not client.connected:
                    color_print(Color.RED, "Ошибка", "Сначала подключитесь к серверу")
                    continue
                if len(parts) < 2:
                    color_print(Color.RED, "Ошибка", "Используйте: upload <файл>")
                    continue
                client.upload_file(parts[1])

            elif action == "echo":
                if not client.connected:
                    color_print(Color.RED, "Ошибка", "Сначала подключитесь к серверу")
                    continue
                text = ' '.join(parts[1:]) if len(parts) > 1 else ""
                response = client.send_command(f"ECHO {text}")
                if response:
                    color_print(Color.CYAN, "Сервер", response)

            elif action == "time":
                if not client.connected:
                    color_print(Color.RED, "Ошибка", "Сначала подключитесь к серверу")
                    continue
                response = client.send_command("TIME")
                if response:
                    color_print(Color.CYAN, "Сервер", f"Текущее время: {response}")

            elif action == "disconnect":
                client.disconnect()

            elif action in ["exit", "quit"]:
                if client.connected:
                    client.send_command("EXIT")
                    client.disconnect()
                color_print(Color.BLUE, "Инфо", "Завершение работы")
                break

            elif action == "help":
                print_help()

            else:
                color_print(Color.RED, "Ошибка", "Неизвестная команда. Введите 'help' для справки")

        except KeyboardInterrupt:
            color_print(Color.BLUE, "Инфо", "\nДля выхода введите 'exit'")
        except Exception as e:
            color_print(Color.RED, "Ошибка", str(e))


if __name__ == "__main__":
    main()