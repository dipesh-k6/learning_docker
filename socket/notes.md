
**Part	**			**Meaning**
socket.socket()	Creates a socket
AF_INET			IPv4 addressing
SOCK_STREAM	TCP
SOCK_DGRAM		UDP


There are two main types we'll study:

- **TCP**: reliable, ordered byte stream, connection-oriented.
- **UDP**: datagrams, no connection establishment, no guaranteed delivery or ordering.



**TCP server lifecycle**
A TCP server generally follows this sequence

1. socket()


				Create a TCP socket.

2. bind()

				Assign an IP address and port.

3. listen()

				Start accepting connection requests.

4. accept()

				Accept a client and get a new connected socket.

5. recv() / send()

				Receive and send bytes.

6. close()

				Close the connection and socket.


.
