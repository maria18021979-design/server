import socket
import threading

lock = threading.Lock()
clients = []

def broadcast(message, sender_socket=None):
    with lock:
        for client in clients[:]:
            if client != sender_socket:
                try:
                    client.send(message.encode("utf-16"))
                except:
                    clients.remove(client)
                    client.close()

def server_thr(client_socket, client_address):
    print(f"Клиент {client_address} подключен.")
    try:
        client_socket.send("Добро пожаловать в чат!".encode("utf-16"))
    except:
        client_socket.close()
        return

    broadcast(f"Клиент {client_address} присоединился к чату.", client_socket)

    try:
        while True:
            data = client_socket.recv(1024)
            if not data:
                break

            message = data.decode("utf-16")
            print(f"{client_address} пришло {message}")

            broadcast(f"{client_address}: {message}", client_socket)

    except:
        pass
    finally:
        with lock:
            if client_socket in clients:
                clients.remove(client_socket)

        client_socket.close()
        print(f"Клиент {client_address} отключен.")
        broadcast(f"Клиент {client_address} покинул чат.")

socket_server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
socket_server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
socket_server.bind(("127.0.0.1", 5002))
socket_server.listen()

print("Сервер запущен и ждет клиента")

while True:
    client_socket, client_addr = socket_server.accept()
    with lock:
        clients.append(client_socket)

    th = threading.Thread(target=server_thr, args=(client_socket, client_addr), daemon=True)
    th.start()