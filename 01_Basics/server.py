import socket
import threading
import json

HOST = "127.0.0.1"
PORT = 5000

clients = {}  # {name: socket}


def handle_client(conn, addr):
    print(f"[NEW CONNECTION] {addr} connected.")
    name = conn.recv(1024).decode()  # First message: client name
    clients[name] = conn
    print(f"[REGISTERED] {name} is now online.")

    try:
        while True:
            data = conn.recv(1024)
            if not data:
                break

            message = json.loads(data.decode())  # Decode JSON message

            if message["to"] == "SERVER":
                if message["msg"] == "/list":
                    # Send list of online users
                    user_list = ", ".join(clients.keys())
                    response = f"[Server] Online users: {user_list}"
                    conn.sendall(response.encode())
                continue

            target = message["to"]
            msg_text = f"{message['from']}: {message['msg']}"

            if target == "ALL":
                # Send to everyone except sender
                for client_name, client_conn in clients.items():
                    if client_name != message["from"]:
                        client_conn.sendall(msg_text.encode())
            else:
                # Send to specific target
                if target in clients:
                    clients[target].sendall(msg_text.encode())
                else:
                    conn.sendall(f"[Server] {target} not found.".encode())
    except:
        pass
    finally:
        print(f"[DISCONNECTED] {name}")
        conn.close()
        del clients[name]


def start():
    server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server.bind((HOST, PORT))
    server.listen()
    print(f"[LISTENING] Server is running on {HOST}:{PORT}")

    try:
        while True:
            conn, addr = server.accept()
            thread = threading.Thread(
                target=handle_client, args=(conn, addr), daemon=True
            )
            thread.start()
            print(f"[ACTIVE CONNECTIONS] {threading.active_count() - 1}")
    except KeyboardInterrupt:
        print("\n[SHUTDOWN] Server stopping...")
    finally:
        server.close()
        print("[SERVER CLOSED]")


if __name__ == "__main__":
    start()
