
import socket

client = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)

message = "Hello using UDP!"

client.sendto(
    message.encode(),
    ("127.0.0.1", 5001)
)

data, address = client.recvfrom(1024)

print("Server replied:", data.decode())

client.close()
