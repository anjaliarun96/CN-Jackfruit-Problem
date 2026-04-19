import socket
import ssl
import time
import math

HOST = "10.195.4.137"
PORT = 5000


def execute_job(job_type, value):
    value = int(value)

    if job_type == "factorial":
        return math.factorial(value)

    elif job_type == "square":
        return value * value

    return "unknown"


def start_worker():
    try:
        context = ssl.create_default_context(ssl.Purpose.SERVER_AUTH)

        # Verify server
        context.load_verify_locations("ca.crt")

        # Worker certificate (same as client cert)
        context.load_cert_chain(certfile="client.crt", keyfile="client.key")

        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        conn = context.wrap_socket(sock, server_hostname="localhost")

        conn.connect((HOST, PORT))

        print("Worker securely connected")

        while True:
            conn.send(b"GET_JOB\n")

            data = conn.recv(1024).decode().strip()

            if data == "NO_JOB":
                time.sleep(2)
                continue

            parts = data.split()

            if parts[0] == "JOB":
                job_id = parts[1]
                job_type = parts[2]
                value = parts[3]

                print(f"Executing {job_id}: {job_type} {value}")

                result = execute_job(job_type, value)

                conn.send(f"RESULT {job_id} {result}\n".encode())

                conn.recv(1024)

    except Exception as e:
        print("Worker error:", e)


if __name__ == "__main__":
    start_worker()