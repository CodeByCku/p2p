import socket
import threading
import json
from config.schema import Config
from pathlib import Path
from omegaconf import OmegaConf

CONFIG_FOLDER = "config"
CONFIG_FILE = "config.yaml"

CONF_ROOT = Path(__file__).parent
CONFIG_PATH = CONF_ROOT / CONFIG_FOLDER / CONFIG_FILE

config_omega = OmegaConf.load(CONFIG_PATH)
config_container = OmegaConf.to_container(config_omega, resolve=True)
config = Config.model_validate(config_container)

HOST = config.server.host
PORT = config.server.port
MY_COLOR = config.colors.green
OTHER_COLOR = config.colors.blue
SERVER_COLOR = config.colors.yellow
END = config.colors.end


def receive_messages(sock, name):
    """Thread for receiving messages"""
    while True:
        try:
            data = sock.recv(1024)
            if not data:
                print("\n[INFO] Connection closed by server.")
                break
            # Display message and redisplay prompt
            print(f"\n{data.decode()}")
            print(f"[{name}] > ", end="", flush=True)
        except socket.error as e:
            print(f"\n[ERROR] Connection lost: {e}")
            break
        except Exception as e:
            print(f"\n[ERROR] {e}")
            break


def main():
    name = input("Enter your name: ").strip()
    if not name:
        print("Name cannot be empty.")
        return

    # Establish connection
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        s.connect((HOST, PORT))
        s.sendall(name.encode())
    except socket.error as e:
        print(f"[ERROR] Could not connect to server: {e}")
        return

    # Start thread for receiving messages
    recv_thread = threading.Thread(target=receive_messages, args=(s, name), daemon=True)
    recv_thread.start()
    print("\n=== Chat Commands ===")
    print("Type 'quit' or 'exit' to leave\n")
    print("Send a message with /list to SERVER to get the list of all active users")

    try:
        while True:
            # Display input line with name
            print("Enter the target name! ")
            user_input = input(f"[{name}] > ").strip()

            if user_input.lower() in ["quit", "exit"]:
                print("[INFO] Disconnecting...")
                break

            if not user_input:
                continue

            if user_input == "SERVER":
                # Request user list from server
                if user_input:
                    option = input(
                        f"Enter /list for getting all active users on the {user_input}:  "
                    )
                    message = json.dumps({"from": name, "to": "SERVER", "msg": option})
                    s.sendall(message.encode())
                    continue
                else:
                    print(f"[ERROR] Unknown command: {user_input}")
                    continue

            # Parse input: @username message or broadcast
            if user_input.startswith("@"):
                # Private message
                target = user_input[1:]
                if not target:
                    print("[ERROR] Target cannot be empty")
                    continue
            else:
                # Broadcast
                target = "ALL"

            text = input(f"[{name}] Message: ").strip()
            if not text:
                print("[ERROR] Message cannot be empty")
                continue

            # Send message as JSON
            message = json.dumps({"from": name, "to": target, "msg": text})
            s.sendall(message.encode())

    except KeyboardInterrupt:
        print("\n[INFO] Interrupted by user.")
    except Exception as e:
        print(f"[ERROR] {e}")
    finally:
        s.close()
        print("[INFO] Disconnected.")


if __name__ == "__main__":
    main()
