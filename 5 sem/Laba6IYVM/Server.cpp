#include <iostream>
#include <fstream>
#include <Winsock2.h>
#include <Ws2bth.h>
#include <BluetoothAPIs.h>
#include <locale.h>

#pragma comment(lib, "Ws2_32.lib")
#pragma comment(lib, "Bthprops.lib")

using namespace std;

// Функция для получения файла
int getFile(SOCKET clientSocket) {
    char fileSize[1000];
    memset(fileSize, '\0', 1000);

    // Получение размера файла
    if (!recv(clientSocket, fileSize, 1000, 0))
        return -1;
    int dataSize = atoi(fileSize);

    if (dataSize <= 0)
        return 0;

    cout << "Receiving file" << endl;

    // Открытие файла для записи
    ofstream outputFile("D:/receivedFile.mp3", ios::out | ios::binary | ios::trunc);
    while (dataSize > 0) {
        char buffer[1024];
        int bytes = recv(clientSocket, buffer, min(1024, dataSize), 0);
        outputFile.write(buffer, bytes);
        dataSize -= bytes;
    }
    outputFile.close();

    // Автоматическое воспроизведение файла
    system("D:/receivedFile.mp3");

    return 0;
}

// Инициализация серверного сокета
SOCKET initServerSocket() {
    SOCKADDR_BTH sockaddrBthServer = { 0 };
    sockaddrBthServer.addressFamily = AF_BTH;
    sockaddrBthServer.serviceClassId = RFCOMM_PROTOCOL_UUID;
    sockaddrBthServer.port = BT_PORT_ANY;

    SOCKET serverSocket = socket(AF_BTH, SOCK_STREAM, BTHPROTO_RFCOMM);
    bind(serverSocket, reinterpret_cast<sockaddr*>(&sockaddrBthServer), sizeof(sockaddrBthServer));

    int addrLen = sizeof(sockaddrBthServer);
    getsockname(serverSocket, reinterpret_cast<sockaddr*>(&sockaddrBthServer), &addrLen);

    return serverSocket;
}

// Ожидание клиента
SOCKET initClientSocket(SOCKET serverSocket) {
    SOCKADDR_BTH sockaddrBthClient = { 0 };
    int clientAddrSize = sizeof(sockaddrBthClient);
    SOCKET clientSocket = accept(serverSocket, reinterpret_cast<sockaddr*>(&sockaddrBthClient), &clientAddrSize);

    return clientSocket;
}

int main() {
    setlocale(LC_ALL, "Russian");

    // Инициализация WSA
    WSADATA wsaData;
    WSAStartup(MAKEWORD(2, 2), &wsaData);

    // Инициализация сервера
    SOCKET serverSocket = initServerSocket();
    listen(serverSocket, SOMAXCONN);
    cout << "Server has started" << endl;

    while (true) {
        cout << "Waiting for connection" << endl;
        SOCKET clientSocket = initClientSocket(serverSocket);
        cout << "Connection established" << endl;

        // Прием файлов
        while (true) {
            int result = getFile(clientSocket);
            if (result == -1)
                break;
        }

        cout << "Client has disconnected" << endl << endl;
        closesocket(clientSocket);
    }

    cout << "Server is shutting down" << endl;
    closesocket(serverSocket);
    WSACleanup();

    return 0;
}