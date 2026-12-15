
import socket

client = socket.socket(socket.AF_INET, socket.SOCK_STREAM)

client.connect(("127.0.0.1", 5000))

message = "Hello from client!"

client.sendall(message.encode())

response = client.recv(1024)

print("Server replied:", response.decode())

client.close()
