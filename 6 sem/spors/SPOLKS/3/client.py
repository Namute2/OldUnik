import socket
import os
import sys
import time
from tqdm import tqdm

# Конфигурация
DEFAULT_CHUNK_SIZE = 4096  # Размер блока для передачи файлов
MAX_RETRIES = 3  # Максимальное количество попыток переподключения
RECONNECT_DELAY = 2  # Задержка между попытками подключения (в секундах)


# Настройка логирования
def setup_logging():
    import logging
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(levelname)s - %(message)s',
        handlers=[
            logging.FileHandler('tcp_client.log'),
            logging.StreamHandler()
        ]
    )
    return logging.getLogger()


logger = setup_logging()


class TCPClient:
    def __init__(self, server_ip, server_port):
        self.server_ip = server_ip
        self.server_port = server_port
        self.sock = None

    def connect(self):
        """Установка соединения с сервером с автоматическими повторами"""
        for attempt in range(1, MAX_RETRIES + 1):
            try:
                self.sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
                self.sock.settimeout(10)  # Таймаут для подключения
                logger.info(f"Попытка подключения {attempt}/{MAX_RETRIES} к {self.server_ip}:{self.server_port}")
                self.sock.connect((self.server_ip, self.server_port))
                logger.info("Подключение установлено")
                return True
            except Exception as e:
                logger.error(f"Ошибка подключения: {e}")
                if attempt < MAX_RETRIES:
                    time.sleep(RECONNECT_DELAY)
                self.sock = None
        return False

    def send_line(self, msg):
        """Отправка строки с добавлением символа новой строки"""
        try:
            data = (msg + "\n").encode()
            self.sock.sendall(data)
            logger.debug(f"Отправлено: {msg}")
        except Exception as e:
            logger.error(f"Ошибка отправки данных: {e}")
            raise

    def read_line(self):
        """Чтение строки до символа новой строки"""
        try:
            data = b""
            while True:
                chunk = self.sock.recv(1)
                if not chunk:
                    break
                data += chunk
                if data.endswith(b"\n"):
                    break
            decoded = data.decode().strip()
            logger.debug(f"Получено: {decoded}")
            return decoded
        except Exception as e:
            logger.error(f"Ошибка чтения данных: {e}")
            raise

    def download_file(self, filename, offset=0):
        """
        Загрузка файла с сервера с поддержкой докачки и проверкой целостности
        """
        try:
            if not self.connect():
                return False

            self.send_line(f"DOWNLOAD {filename} {offset}")
            resp = self.read_line()

            if not resp.startswith("FILESIZE"):
                logger.error(f"Ошибка сервера: {resp}")
                return False

            try:
                filesize = int(resp.split()[1])
            except ValueError:
                logger.error("Неверный формат размера файла")
                return False

            total_to_receive = filesize - offset
            if total_to_receive <= 0:
                logger.info("Файл уже полностью загружен")
                return True

            out_filename = "downloaded_" + os.path.basename(filename)
            logger.info(f"Начало загрузки '{filename}' ({total_to_receive} байт) -> '{out_filename}'")

            try:
                mode = 'ab' if offset > 0 else 'wb'
                with open(out_filename, mode) as f, tqdm(
                        total=total_to_receive,
                        unit='B',
                        unit_scale=True,
                        unit_divisor=1024,
                        desc=f"Загрузка {filename}"
                ) as pbar:
                    received = 0
                    while received < total_to_receive:
                        chunk = self.sock.recv(min(DEFAULT_CHUNK_SIZE, total_to_receive - received))
                        if not chunk:
                            break
                        f.write(chunk)
                        received += len(chunk)
                        pbar.update(len(chunk))

                if received != total_to_receive:
                    logger.error(f"Неполная загрузка: {received}/{total_to_receive} байт")
                    return False

                logger.info(f"Файл успешно сохранён как '{out_filename}'")
                final_msg = self.read_line()
                if final_msg:
                    logger.info(f"Сервер: {final_msg}")
                return True

            except IOError as e:
                logger.error(f"Ошибка записи файла: {e}")
                return False

        except Exception as e:
            logger.error(f"Ошибка при загрузке файла: {e}")
            return False
        finally:
            if self.sock:
                self.sock.close()

    def upload_file(self, filename):
        """
        Отправка файла на сервер с поддержкой докачки и проверкой целостности
        """
        if not os.path.exists(filename):
            logger.error(f"Файл '{filename}' не найден")
            return False

        filesize = os.path.getsize(filename)
        logger.info(f"Подготовка к отправке файла '{filename}' ({filesize} байт)")

        try:
            if not self.connect():
                return False

            self.send_line(f"UPLOAD {os.path.basename(filename)} {filesize}")
            resp = self.read_line()

            if not resp.startswith("OFFSET"):
                logger.error(f"Ошибка сервера: {resp}")
                return False

            try:
                offset = int(resp.split()[1])
            except ValueError:
                logger.error("Неверный формат offset")
                return False

            logger.info(f"Начало отправки с offset {offset}")
            if offset >= filesize:
                logger.info("Файл уже полностью отправлен")
                return True

            try:
                with open(filename, "rb") as f, tqdm(
                        initial=offset,
                        total=filesize,
                        unit='B',
                        unit_scale=True,
                        unit_divisor=1024,
                        desc=f"Отправка {filename}"
                ) as pbar:
                    f.seek(offset)
                    sent = offset
                    while sent < filesize:
                        chunk = f.read(DEFAULT_CHUNK_SIZE)
                        if not chunk:
                            break
                        self.sock.sendall(chunk)
                        sent += len(chunk)
                        pbar.update(len(chunk))

                if sent != filesize:
                    logger.error(f"Неполная отправка: {sent}/{filesize} байт")
                    return False

                logger.info(f"Файл '{filename}' успешно отправлен")
                final_msg = self.read_line()
                if final_msg:
                    logger.info(f"Сервер: {final_msg}")
                return True

            except IOError as e:
                logger.error(f"Ошибка чтения файла: {e}")
                return False

        except Exception as e:
            logger.error(f"Ошибка при отправке файла: {e}")
            return False
        finally:
            if self.sock:
                self.sock.close()

    def send_command(self, command):
        """Отправка простой команды (ECHO, TIME и т.д.)"""
        try:
            if not self.connect():
                return None

            self.send_line(command)
            response = self.read_line()
            logger.info(f"Ответ сервера: {response}")
            return response
        except Exception as e:
            logger.error(f"Ошибка при выполнении команды: {e}")
            return None
        finally:
            if self.sock:
                self.sock.close()


def print_help():
    """Вывод справки по доступным командам"""
    print("\nДоступные команды:")
    print("  HELP             - Показать эту справку")
    print("  ECHO <текст>     - Тест эхо-запроса")
    print("  TIME             - Получить время сервера")
    print("  UPLOAD <файл>    - Отправить файл на сервер")
    print("  DOWNLOAD <файл>  - Получить файл с сервера")
    print("  CLOSE|EXIT|QUIT  - Завершить работу")
    print("  STATS            - Показать статистику передачи")
    print("  RECONNECT        - Переподключиться к серверу")


def interactive_client():
    """Интерактивный режим работы клиента"""
    print("=== TCP File Transfer Client ===")

    try:
        server_ip = input("Введите IP сервера: ").strip() or "localhost"
        server_port = int(input("Введите порт сервера: ").strip() or "12345")
    except ValueError:
        logger.error("Неверный формат порта")
        return

    client = TCPClient(server_ip, server_port)
    print_help()

    while True:
        try:
            cmd = input("\nКоманда> ").strip().upper()
            if not cmd:
                continue

            parts = cmd.split()
            action = parts[0]

            if action == "HELP":
                print_help()
            elif action == "DOWNLOAD":
                if len(parts) < 2:
                    logger.error("Использование: DOWNLOAD <имя файла> [offset]")
                    continue
                offset = int(parts[2]) if len(parts) >= 3 and parts[2].isdigit() else 0
                client.download_file(parts[1], offset)
            elif action == "UPLOAD":
                if len(parts) < 2:
                    logger.error("Использование: UPLOAD <имя файла>")
                    continue
                client.upload_file(parts[1])
            elif action in ["CLOSE", "EXIT", "QUIT"]:
                response = client.send_command(cmd)
                if response:
                    logger.info(f"Сервер: {response}")
                logger.info("Завершение работы клиента")
                break
            elif action == "RECONNECT":
                logger.info("Попытка переподключения...")
                if client.connect():
                    logger.info("Переподключение успешно")
                else:
                    logger.error("Не удалось переподключиться")
            else:
                response = client.send_command(cmd)
                if response is None:
                    logger.error("Не удалось выполнить команду")

        except KeyboardInterrupt:
            logger.info("\nДля выхода введите 'exit'")
            continue
        except Exception as e:
            logger.error(f"Неожиданная ошибка: {e}")


if __name__ == "__main__":
    try:
        interactive_client()
    except Exception as e:
        logger.error(f"Критическая ошибка: {e}")
        sys.exit(1)