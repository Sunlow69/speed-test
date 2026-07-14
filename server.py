#!/usr/bin/env python3
"""
Internet Speed Test Server
==========================
Multi-threaded TCP server that handles ping, download, and upload speed tests.
Supports concurrent clients with configurable test parameters.

Author: Speed Test Application
Version: 1.0.0
License: MIT
"""

import socket
import threading
import time
import random
import logging
import json
import os
import sys
from datetime import datetime
from threading import Thread, Lock

# ============================================================================
# CONFIGURATION AND LOGGING SETUP
# ============================================================================

class ServerConfig:
    """Manages server configuration from JSON file."""
    
    def __init__(self, config_path='server_config.json'):
        """
        Load server configuration from JSON file.
        
        Args:
            config_path (str): Path to configuration file
            
        Raises:
            FileNotFoundError: If config file doesn't exist
            json.JSONDecodeError: If config file is invalid JSON
        """
        try:
            with open(config_path, 'r') as f:
                self.config = json.load(f)
        except FileNotFoundError:
            print(f"Error: Configuration file '{config_path}' not found!")
            sys.exit(1)
        except json.JSONDecodeError as e:
            print(f"Error: Invalid JSON in configuration file: {e}")
            sys.exit(1)
    
    def get(self, key_path):
        """
        Get configuration value using dot notation.
        
        Args:
            key_path (str): Path like 'server.host' or 'test.test_duration'
            
        Returns:
            Configuration value or None if not found
        """
        keys = key_path.split('.')
        value = self.config
        for key in keys:
            value = value.get(key)
            if value is None:
                return None
        return value


def setup_logging(config):
    """
    Setup logging to both file and console.
    
    Args:
        config (ServerConfig): Configuration object
        
    Returns:
        logging.Logger: Configured logger instance
    """
    log_level = config.get('logging.level')
    log_file = config.get('logging.file')
    log_format = config.get('logging.format')
    date_format = config.get('logging.date_format')
    
    # Create logs directory if it doesn't exist
    log_dir = os.path.dirname(log_file)
    if log_dir and not os.path.exists(log_dir):
        os.makedirs(log_dir)
    
    # Configure logging
    logger = logging.getLogger('SpeedTest')
    logger.setLevel(getattr(logging, log_level))
    
    formatter = logging.Formatter(log_format, datefmt=date_format)
    
    # File handler
    file_handler = logging.FileHandler(log_file)
    file_handler.setLevel(getattr(logging, log_level))
    file_handler.setFormatter(formatter)
    logger.addHandler(file_handler)
    
    # Console handler
    console_handler = logging.StreamHandler()
    console_handler.setLevel(getattr(logging, log_level))
    console_handler.setFormatter(formatter)
    logger.addHandler(console_handler)
    
    return logger


# ============================================================================
# SPEED TEST SERVER CLASS
# ============================================================================

class SpeedTestServer:
    """
    Multi-threaded TCP server for speed testing.
    
    Handles three types of tests:
    1. PING: Echo test to measure latency (RTT)
    2. DOWNLOAD: Server sends random data, client measures speed
    3. UPLOAD: Client sends random data, server measures speed
    """
    
    def __init__(self, config):
        """
        Initialize server with configuration.
        
        Args:
            config (ServerConfig): Configuration object
        """
        self.config = config
        self.logger = setup_logging(config)
        
        # Server socket configuration
        self.host = config.get('server.host')
        self.port = config.get('server.port')
        self.timeout = config.get('server.timeout')
        self.buffer_size = config.get('server.buffer_size')
        self.max_connections = config.get('server.max_connections')
        
        # Test configuration
        self.test_duration = config.get('test.test_duration')
        self.packet_sizes = config.get('test.packet_sizes')
        
        # Server state
        self.server_socket = None
        self.running = False
        self.client_counter = 0
        self.client_lock = Lock()
        self.stats_lock = Lock()
        self.stats = {
            'total_clients': 0,
            'active_clients': 0,
            'total_bytes_sent': 0,
            'total_bytes_received': 0,
            'total_tests': 0
        }
    
    def log_client_info(self, client_id, message):
        """Log information with client ID prefix."""
        self.logger.info(f"[Client {client_id:03d}] {message}")
    
    def log_client_debug(self, client_id, message):
        """Log debug info with client ID prefix."""
        self.logger.debug(f"[Client {client_id:03d}] {message}")
    
    def start(self):
        """
        Start the server and listen for incoming connections.
        
        Creates server socket, binds to host:port, and starts accepting
        connections. Each connection is handled in a separate thread.
        
        Raises:
            OSError: If unable to bind to socket
        """
        try:
            # Create TCP/IP socket
            self.server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            self.server_socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
            self.server_socket.bind((self.host, self.port))
            self.server_socket.listen(self.max_connections)
            
            self.running = True
            self.logger.info(f"Speed Test Server started on {self.host}:{self.port}")
            self.logger.info(f"Configuration: Duration={self.test_duration}s, "
                           f"Buffer={self.buffer_size} bytes, "
                           f"Max Connections={self.max_connections}")
            self.logger.info("Waiting for connections...")
            
            # Accept connections in loop
            while self.running:
                try:
                    # Accept incoming connection
                    client_socket, client_address = self.server_socket.accept()
                    
                    # Optimize socket for low latency
                    client_socket.setsockopt(socket.IPPROTO_TCP, socket.TCP_NODELAY, 1)
                    client_socket.setsockopt(socket.SOL_SOCKET, socket.SO_KEEPALIVE, 1)
                    
                    # Assign client ID
                    with self.client_lock:
                        self.client_counter += 1
                        client_id = self.client_counter
                        self.stats['total_clients'] += 1
                        self.stats['active_clients'] += 1
                    
                    self.log_client_info(client_id, 
                        f"Connected from {client_address[0]}:{client_address[1]}")
                    
                    # Handle client in separate thread
                    client_thread = Thread(
                        target=self.handle_client,
                        args=(client_socket, client_address, client_id),
                        daemon=True
                    )
                    client_thread.start()
                    
                except KeyboardInterrupt:
                    self.running = False
                    self.logger.info("Server shutdown requested")
                    break
                except Exception as e:
                    self.logger.error(f"Error accepting connection: {e}")
                    
        except OSError as e:
            self.logger.error(f"Failed to start server: {e}")
            sys.exit(1)
        finally:
            self.shutdown()
    
    def handle_client(self, client_socket, client_address, client_id):
        """
        Handle individual client connection.
        
        Processes incoming commands and delegates to appropriate test handler.
        
        Args:
            client_socket (socket.socket): Connected client socket
            client_address (tuple): Client address (host, port)
            client_id (int): Unique client identifier
        """
        try:
            # Set socket timeout
            client_socket.settimeout(self.timeout)
            
            while self.running:
                try:
                    # Receive command from client
                    data = client_socket.recv(1024).decode('utf-8').strip()
                    
                    if not data:
                        self.log_client_info(client_id, "Client disconnected")
                        break
                    
                    # Parse command
                    parts = data.split()
                    command = parts[0].upper()
                    
                    self.log_client_debug(client_id, f"Received command: {command}")
                    
                    # Dispatch to appropriate handler
                    if command == 'PING':
                        # Ping test: simple echo with timestamp
                        timestamp = parts[1] if len(parts) >= 2 else ""
                        self.handle_ping_test(client_socket, timestamp, client_id)
                    
                    elif command == 'START_DOWNLOAD_TEST':
                        # Download test: send data to client
                        if len(parts) >= 2:
                            packet_size = int(parts[1])
                        else:
                            packet_size = self.packet_sizes[
                                self.config.get('test.default_packet_size')
                            ]
                        self.handle_download_test(client_socket, packet_size, client_id)
                    
                    elif command == 'START_UPLOAD_TEST':
                        # Upload test: receive data from client
                        if len(parts) >= 2:
                            expected_duration = int(parts[1])
                        else:
                            expected_duration = self.test_duration
                        self.handle_upload_test(client_socket, expected_duration, client_id)
                    
                    elif command == 'QUIT':
                        self.log_client_info(client_id, "Client requested disconnect")
                        break
                    
                    else:
                        self.log_client_debug(client_id, f"Unknown command: {command}")
                        client_socket.send(b'ERROR Unknown command\n')
                
                except socket.timeout:
                    self.logger.warning(f"[Client {client_id:03d}] Socket timeout")
                    break
                except UnicodeDecodeError:
                    self.logger.error(f"[Client {client_id:03d}] Failed to decode message")
                    break
                except Exception as e:
                    self.logger.error(f"[Client {client_id:03d}] Error: {e}")
                    break
        
        finally:
            # Cleanup
            try:
                client_socket.close()
            except:
                pass
            
            with self.client_lock:
                self.stats['active_clients'] -= 1
            
            self.log_client_info(client_id, "Connection closed")
    
    def handle_ping_test(self, client_socket, timestamp, client_id):
        """
        Handle PING test - simple echo with timestamp.
        
        Protocol:
        Client: PING <timestamp>
        Server: PONG <timestamp>
        
        Args:
            client_socket (socket.socket): Connected client socket
            timestamp (str): The timestamp from the client's PING message
            client_id (int): Client identifier
        """
        try:
            # Send pong with same timestamp (for RTT calculation)
            response = f"PONG {timestamp}\n".encode('utf-8')
            client_socket.sendall(response)
            
            self.log_client_debug(client_id, "PING test completed")
            
            with self.stats_lock:
                self.stats['total_tests'] += 1
        
        except Exception as e:
            self.logger.error(f"[Client {client_id:03d}] Ping test error: {e}")
    
    def handle_download_test(self, client_socket, packet_size, client_id):
        """
        Handle DOWNLOAD test - server sends random data to client.
        
        Generates random data packets and sends continuously for test_duration.
        Memory-efficient: generates data on-the-fly, doesn't buffer entire transfer.
        
        Protocol:
        Client: START_DOWNLOAD_TEST <packet_size>
        Server: Sends random data for test_duration seconds
        Server: TEST_COMPLETE <total_bytes_sent>
        
        Args:
            client_socket (socket.socket): Connected client socket
            packet_size (int): Size of each data packet in bytes
            client_id (int): Client identifier
        """
        try:
            self.log_client_info(client_id, 
                f"Starting download test ({packet_size} byte packets, {self.test_duration}s)")
            
            # Send acknowledgment
            client_socket.send(b'READY\n')
            
            total_bytes = 0
            start_time = time.time()
            end_time = start_time + self.test_duration
            
            # Send random data until duration expires
            while time.time() < end_time:
                # Generate random data packet on-the-fly
                data = os.urandom(packet_size)
                
                try:
                    client_socket.sendall(data)
                    total_bytes += len(data)
                except socket.timeout:
                    break
            
            elapsed_time = time.time() - start_time
            mbps = (total_bytes * 8) / (elapsed_time * 1_000_000)
            
            # Send test completion
            completion_msg = f"TEST_COMPLETE {total_bytes}\n"
            client_socket.send(completion_msg.encode('utf-8'))
            
            self.log_client_info(client_id, 
                f"Download test complete: {total_bytes:,} bytes in {elapsed_time:.2f}s "
                f"({mbps:.2f} Mbps)")
            
            with self.stats_lock:
                self.stats['total_bytes_sent'] += total_bytes
                self.stats['total_tests'] += 1
        
        except Exception as e:
            self.logger.error(f"[Client {client_id:03d}] Download test error: {e}")
    
    def handle_upload_test(self, client_socket, expected_duration, client_id):
        """
        Handle UPLOAD test - server receives data from client.
        
        Receives data packets from client for test_duration and measures throughput.
        Memory-efficient: doesn't buffer data, just counts bytes.
        
        Protocol:
        Client: START_UPLOAD_TEST <duration>
        Client: Sends random data for duration seconds
        Server: TEST_COMPLETE <total_bytes_received>
        
        Args:
            client_socket (socket.socket): Connected client socket
            expected_duration (int): Expected test duration in seconds
            client_id (int): Client identifier
        """
        try:
            self.log_client_info(client_id, 
                f"Starting upload test ({expected_duration}s)")
            
            # Send acknowledgment
            client_socket.send(b'READY\n')
            
            total_bytes = 0
            start_time = time.time()
            end_time = start_time + expected_duration + 5  # 5 second buffer
            
            # Receive data until timeout or client closes
            while time.time() < end_time:
                try:
                    data = client_socket.recv(self.buffer_size)
                    if not data:
                        break
                    total_bytes += len(data)
                except socket.timeout:
                    break
            
            elapsed_time = time.time() - start_time
            
            # Prevent division by zero
            if elapsed_time > 0:
                mbps = (total_bytes * 8) / (elapsed_time * 1_000_000)
            else:
                mbps = 0
            
            # Send test completion
            completion_msg = f"TEST_COMPLETE {total_bytes}\n"
            client_socket.send(completion_msg.encode('utf-8'))
            
            self.log_client_info(client_id, 
                f"Upload test complete: {total_bytes:,} bytes in {elapsed_time:.2f}s "
                f"({mbps:.2f} Mbps)")
            
            with self.stats_lock:
                self.stats['total_bytes_received'] += total_bytes
                self.stats['total_tests'] += 1
        
        except Exception as e:
            self.logger.error(f"[Client {client_id:03d}] Upload test error: {e}")
    
    def print_stats(self):
        """Print server statistics."""
        with self.stats_lock:
            stats = self.stats.copy()
        
        print("\n" + "="*60)
        print("Server Statistics".center(60))
        print("="*60)
        print(f"Total Clients Connected:    {stats['total_clients']}")
        print(f"Currently Active Clients:   {stats['active_clients']}")
        print(f"Total Tests Run:            {stats['total_tests']}")
        print(f"Total Data Sent:            {stats['total_bytes_sent'] / (1024**2):.2f} MB")
        print(f"Total Data Received:        {stats['total_bytes_received'] / (1024**2):.2f} MB")
        print("="*60 + "\n")

    def request_shutdown(self):
        """Request a graceful shutdown from another thread."""
        self.running = False

        if self.server_socket:
            try:
                self.server_socket.close()
            except:
                pass
    
    def shutdown(self):
        """Shutdown server and cleanup resources."""
        self.logger.info("Shutting down server...")

        self.request_shutdown()
        
        self.print_stats()
        self.logger.info("Server stopped")


# ============================================================================
# MAIN ENTRY POINT
# ============================================================================

def main():
    """Main entry point for server application."""
    try:
        # Load configuration
        config = ServerConfig()
        
        # Create and start server
        server = SpeedTestServer(config)
        
        print(f"""
╔════════════════════════════════════════════════════════════════╗
║     Internet Speed Test Server v1.0                            ║
║     Starting server on {server.host}:{server.port}...
╚════════════════════════════════════════════════════════════════╝
        """)

        print("Press Enter or type q then Enter to stop the server and show statistics.\n")

        server_thread = Thread(target=server.start, daemon=True)
        server_thread.start()

        try:
            while server_thread.is_alive():
                command = input()
                if command.strip().lower() in {"", "q", "quit", "exit"}:
                    server.request_shutdown()
                    break
        except KeyboardInterrupt:
            server.request_shutdown()

        server_thread.join()
    
    except KeyboardInterrupt:
        print("\n\nServer interrupted by user")
    except Exception as e:
        print(f"Fatal error: {e}")
        sys.exit(1)


if __name__ == '__main__':
    main()
