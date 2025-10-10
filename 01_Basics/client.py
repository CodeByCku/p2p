import socket
import threading
import json

HOST = '127.0.0.1'
PORT = 5000


def receive_messages(sock):
    while True:
        try:
            data = sock.recv(1024)
            if not data:
                break
            print("\n" + data.decode())
        except:
            print("[ERROR] Connection lost.")
            break


def main():
    name = input("Enter your name: ").strip()
    if not name:
        print("Name cannot be empty.")
        return

    s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    s.connect((HOST, PORT))
    s.sendall(name.encode())  # send name first

    # Thread for receiving messages
    threading.Thread(target=receive_messages, args=(s,), daemon=True).start()

    print("\nYou can now send messages!")
    print("Type 'quit' at any time to exit.\n")

    while True:
        target = input("Enter recipient (ALL for everyone): ").strip()
        if target.lower() == "quit":
            break
        if not target:
            target = "ALL"  # default broadcast

        text = input("Enter your message: ").strip()
        if text.lower() == "quit":
            break
        if not text:
            print("Cannot send empty message.")
            continue

        # Build JSON message
        message = json.dumps({"from": name, "to": target, "msg": text})
        s.sendall(message.encode())

    s.close()


if __name__ == "__main__":
    main()
