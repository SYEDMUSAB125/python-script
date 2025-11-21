import socket
import os
import time
from datetime import datetime

# Create logs folder
if not os.path.exists("logs"):
    os.makedirs("logs")

HOST = "0.0.0.0"
PORT = 2222

BANNER = "SSH-2.0-OpenSSH_7.6p1 FakeHoneypot\r\n"


def log_data(ip, data):
    timestamp = datetime.utcnow().strftime("%Y%m%d_%H%M%S")
    filename = f"logs/{ip}_{timestamp}.log"

    with open(filename, "a") as f:
        f.write(data + "\n")

    print(f"[+] Logged -> {filename}")


def fake_progress(conn):
    """Show fake hacking progress bar."""
    steps = ["25%", "50%", "75%", "100%"]

    conn.sendall(b"\nConnecting to your target...\n")

    for s in steps:
        conn.sendall(f"[{s}]\n".encode())
        time.sleep(0.4)

    conn.sendall(b"Successfully connected to your target!\n\n")


def start_honeypot():
    print(f"[+] Honeypot listening on port {PORT} ...")

    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    sock.bind((HOST, PORT))
    sock.listen(5)

    while True:
        conn, addr = sock.accept()
        ip, port = addr

        print(f"[+] New connection from {ip}:{port}")

        # Send banner
        conn.sendall(BANNER.encode())
        time.sleep(0.5)

        # Fake hacking progress bar
        fake_progress(conn)

        # Ask for username
        conn.sendall(b"login: ")
        username = conn.recv(1024).decode(errors="ignore").strip()
        log_data(ip, f"Username: {username}")

        # Ask for password
        conn.sendall(b"Password: ")
        password = conn.recv(1024).decode(errors="ignore").strip()
        log_data(ip, "Password: [REDACTED]")

        # Enter fake shell
        conn.sendall(b"\nAccess Granted.\n")
        conn.sendall(b"Write command here:\n")
        conn.sendall(b"root@server:~$ ")

        while True:
            data = conn.recv(1024)

            if not data:
                break

            cmd = data.decode(errors="ignore").strip()
            log_data(ip, f"Command: {cmd}")

            # Fake command responses
            if cmd == "ls":
                conn.sendall(b"bin  boot  etc  home  var\r\n")
            elif cmd == "whoami":
                conn.sendall(b"root\r\n")
            elif cmd == "pwd":
                conn.sendall(b"/root\r\n")
            elif cmd in ["exit", "logout"]:
                conn.sendall(b"Bye!\r\n")
                break
            else:
                conn.sendall(b"bash: unknown command\r\n")

            conn.sendall(b"root@server:~$ ")

        conn.close()
        print(f"[+] Connection from {ip} closed.")


if __name__ == "__main__":
    start_honeypot()
