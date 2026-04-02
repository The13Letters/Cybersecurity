#Fast port scanner written in python

#import statements
import socket as sock
import argparse
from colorama import Fore, init
from threading import Thread, Lock
from queue import Queue
from tqdm import tqdm
import time

#Initialize colorama
init()

#Constants
GREEN = Fore.GREEN
GRAY = Fore.LIGHTBLACK_EX
RESET = Fore.RESET
NUM_THREADS = 200

#Create thread lock and queue
lock = Lock()
portQueue = Queue()

#Function to determine if port is open
def is_open(host, port, open_ports):
    localSock = sock.socket()
    try:
        localSock.connect((host, port))
        localSock.settimeout(0.5)
    except:
        return False
    else:
        with lock:
            open_ports.append(port)
        return True
    finally:
        localSock.close()

#Function for scanning ports from the queue
def scan_ports(host, pbar, open_ports):
    global portQueue
    while not portQueue.empty():
        port = portQueue.get()
        is_open(host, port, open_ports)
        pbar.update(1)
        portQueue.task_done()

#Main function to start threads and add ports to the queue
def main(host, ports):
    global portQueue
    for port in ports:
        portQueue.put(port)

    open_ports = []
    with tqdm(total=len(ports), desc="Scanning Ports", unit="port") as pbar:
        for _ in range(NUM_THREADS):
            worker = Thread(target=scan_ports, args=(host, pbar, open_ports))
            worker.daemon = True
            worker.start()
        portQueue.join()

    # Print results after scanning
    print("\nScan complete.")
    if open_ports:
        print(f"Open ports on {host}:")
        for port in sorted(open_ports):
            try:
                service = sock.getservbyport(port)
            except OSError:
                service = "unknown"
            print(f"  Port {port:<6} open  ({service})")
    else:
        print(f"No open ports found on {host} in the specified range.")

#Entry point
if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Speedy Port Scanner")
    parser.add_argument("host", help="The target host to scan")
    parser.add_argument("--ports", "-p", dest="port_range",default="1-65535", help="Port range to scan, default is 1-65535 (all ports)")
    args = parser.parse_args()
    
    host, port_range = args.host, args.port_range
    start_port, end_port = map(int, port_range.split('-'))
    ports = [port for port in range(start_port, end_port + 1)]
    main(host, ports)