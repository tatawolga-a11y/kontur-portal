"""Запуск учебного сервера и проброс его loopback-порта для Docker."""
import socket
import subprocess
import threading

HOST = "0.0.0.0"
PORT = 8775
UPSTREAM = ("127.0.0.1", 8776)


def forward(source, destination):
    try:
        while data := source.recv(65536):
            destination.sendall(data)
    except OSError:
        pass
    finally:
        try:
            destination.shutdown(socket.SHUT_WR)
        except OSError:
            pass


def handle(client):
    try:
        with socket.create_connection(UPSTREAM, timeout=10) as upstream:
            threading.Thread(target=forward, args=(upstream, client), daemon=True).start()
            forward(client, upstream)
    except OSError:
        client.close()


with socket.socket() as listener:
    listener.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    listener.bind((HOST, PORT))
    listener.listen()
    with subprocess.Popen(["python", "-u", "server.py", "--port", "8776"]) as server:
        try:
            while server.poll() is None:
                listener.settimeout(1)
                try:
                    client, _ = listener.accept()
                except TimeoutError:
                    continue
                threading.Thread(target=handle, args=(client,), daemon=True).start()
        except KeyboardInterrupt:
            server.terminate()
            server.wait()
