import socket
import ssl
import sys

HOST = "10.195.4.137"
PORT = 5000


def submit_job(job):
    try:
        context = ssl.create_default_context(ssl.Purpose.SERVER_AUTH)

        # Verify server certificate
        context.load_verify_locations("ca.crt")

        # Client certificate (authentication)
        context.load_cert_chain(certfile="client.crt", keyfile="client.key")

        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        conn = context.wrap_socket(sock, server_hostname="localhost")

        conn.connect((HOST, PORT))

        print("Securely connected to server")

        message = f"SUBMIT {job}\n"
        conn.send(message.encode())

        response = conn.recv(1024).decode()
        print("Server:", response.strip())

        conn.close()

    except Exception as e:
        print("Client error:", e)


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python client.py <job_type> <value>")
        sys.exit()

    job = " ".join(sys.argv[1:])
    submit_job(job)
