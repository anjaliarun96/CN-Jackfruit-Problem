import socket
import ssl
import threading
import queue
import uuid

HOST = "0.0.0.0"
PORT = 5000

job_queue = queue.Queue()
in_progress = {}
completed = {}

lock = threading.Lock()


def handle_connection(conn):
    try:
        while True:
            data = conn.recv(1024).decode()

            if not data:
                break

            parts = data.strip().split()

            if parts[0] == "SUBMIT":
                job_id = str(uuid.uuid4())
                job_data = " ".join(parts[1:])

                with lock:
                    job_queue.put((job_id, job_data))

                conn.send(f"JOB_ACCEPTED {job_id}\n".encode())

            elif parts[0] == "GET_JOB":
                with lock:
                    if job_queue.empty():
                        conn.send(b"NO_JOB\n")
                        continue

                    job_id, job_data = job_queue.get()
                    in_progress[job_id] = job_data

                conn.send(f"JOB {job_id} {job_data}\n".encode())

            elif parts[0] == "RESULT":
                job_id = parts[1]
                result = " ".join(parts[2:])

                with lock:
                    if job_id in in_progress:
                        del in_progress[job_id]
                        completed[job_id] = result

                conn.send(b"ACK\n")

    except Exception as e:
        print("Connection error:", e)

    finally:
        conn.close()


def start_server():
    context = ssl.create_default_context(ssl.Purpose.CLIENT_AUTH)

    # Server certificate
    context.load_cert_chain(certfile="server.crt", keyfile="server.key")

    # Require client certificate
    context.load_verify_locations("ca.crt")
    context.verify_mode = ssl.CERT_REQUIRED

    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    sock.bind((HOST, PORT))
    sock.listen(5)

    print("Secure server running on port", PORT)

    while True:
        client_sock, addr = sock.accept()

        try:
            conn = context.wrap_socket(client_sock, server_side=True)

            print("Secure connection from:", addr)

            cert = conn.getpeercert()
            print("Client verified:", cert.get("subject", "Unknown"))

            threading.Thread(target=handle_connection, args=(conn,)).start()

        except ssl.SSLError as e:
            print("SSL error:", e)
            client_sock.close()


if __name__ == "__main__":
    start_server()