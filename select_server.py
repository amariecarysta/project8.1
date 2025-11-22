# Example usage:
#
# python select_server.py 3490

import sys
import socket
import select

def run_server(port):
    listen_sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    listen_sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    listen_sock.bind(("", port))  # listen on all on port
    listen_sock.listen()
    listen_sock.setblocking(False) #put listening socket into non-blocking


    inputs = [listen_sock]

    print ("waiting for connections...")

    #main loop, run forever, until stopped
    try:
        while True:
            readable, _, _ = select.select(inputs, [], [])
            #loop over all sockets that are ready to be read
            for s in readable:
                if s is listen_sock:
                    #new client connection
                    conn, addr = listen_sock.accept()
                    conn.setblocking(False) #non-blocking
                    inputs.append(conn)
                    print(f"{addr}: connected")
                else:
                    #data from an existing client, or disconnect
                    try:
                        data = s.recv(1024)

                    #client reset connection unexpectedly    
                    except ConnectionResetError:
                        addr = s.getpeername() #retrieving the address anyways
                        print(f"{addr}: disconnected")
                        inputs.remove(s) #stop monitoring socket
                        s.close()
                        continue

                    if data:
                        addr = s.getpeername()
                        print(f"{addr} {len(data)} bytes: {data!r}")
                    else:
                        #no data, then clean disconnect
                        addr = s.getpeername()
                        print(f"{addr}: disconnected")
                        inputs.remove(s)
                        s.close()
    finally:
        for s in inputs:
            s.close()

#--------------------------------#
# Do not modify below this line! #
#--------------------------------#

def usage():
    print("usage: select_server.py port", file=sys.stderr)

def main(argv):
    try:
        port = int(argv[1])
    except:
        usage()
        return 1

    run_server(port)

if __name__ == "__main__":
    sys.exit(main(sys.argv))
