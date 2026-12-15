
import socket

server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)

server.bind(("127.0.0.1", 5000))
server.listen()

print("Server is waiting for a connection...")

connection, address = server.accept()

print("Connected by:", address)

while True:
    data = connection.recv(1024)

    if not data:
        print("Client disconnected.")
        break

    print("Received:", data.decode())

    connection.sendall(data)

connection.close()
server.close()
