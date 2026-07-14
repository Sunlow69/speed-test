#!/usr/bin/env python3
"""
Internet Speed Test Client
===========================
Client application that connects to speed test server and runs comprehensive
network speed tests. Measures ping latency, download speed, and upload speed.
 
Author: Speed Test Application
Version: 1.0.0
License: MIT
"""
 
import socket
import time
import random
import logging
import json
import os
import sys
import threading
import statistics
from datetime import datetime
 
# ============================================================================
# CONFIGURATION AND LOGGING SETUP
# ============================================================================
 
class ClientConfig:
    """Manages client configuration from JSON file."""
    
    def __init__(self, config_path='client_config.json'):
        """
        Load client configuration from JSON file.
        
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
            key_path (str): Path like 'connection.server_host'
            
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
        config (ClientConfig): Configuration object
        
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
    
    # Console handler (only warnings and above)
    console_handler = logging.StreamHandler()
    console_handler.setLevel(logging.WARNING)
    console_handler.setFormatter(formatter)
    logger.addHandler(console_handler)
    
    return logger
 
 
# ============================================================================
# SPEED MEASUREMENTS AND STATISTICS
# ============================================================================
 
class SpeedStatistics:
    """
    Track and calculate speed statistics.
    
    Maintains running averages, peak speeds, and other metrics
    during test execution.
    """
    
    def __init__(self):
        """Initialize statistics tracker."""
        self.measurements = []
        self.total_bytes = 0
        self.start_time = None
        self.end_time = None
    
    def add_measurement(self, bytes_received, elapsed_time):
        """
        Record a speed measurement.
        
        Args:
            bytes_received (int): Bytes transferred in interval
            elapsed_time (float): Time elapsed for this interval
        """
        if elapsed_time > 0:
            # Convert to Mbps
            mbps = (bytes_received * 8) / (elapsed_time * 1_000_000)
            self.measurements.append(mbps)
            self.total_bytes += bytes_received
    
    def get_current_speed(self):
        """Get most recent speed measurement in Mbps."""
        return self.measurements[-1] if self.measurements else 0
    
    def get_average_speed(self):
        """Get average speed in Mbps."""
        if not self.measurements:
            return 0
        return sum(self.measurements) / len(self.measurements)
    
    def get_peak_speed(self):
        """Get peak (maximum) speed in Mbps."""
        return max(self.measurements) if self.measurements else 0
    
    def get_min_speed(self):
        """Get minimum speed in Mbps."""
        return min(self.measurements) if self.measurements else 0
 
 
# ============================================================================
# SPEED TEST CLIENT CLASS
# ============================================================================
 
class SpeedTestClient:
    """
    Client for network speed testing.
    
    Performs three tests:
    1. PING: Measure latency (RTT) in milliseconds
    2. DOWNLOAD: Measure download speed in Mbps
    3. UPLOAD: Measure upload speed in Mbps
    """
    
    def __init__(self, config):
        """
        Initialize client with configuration.
        
        Args:
            config (ClientConfig): Configuration object
        """
        self.config = config
        self.logger = setup_logging(config)
        
        # Connection parameters
        self.server_host = config.get('connection.server_host')
        self.server_port = config.get('connection.server_port')
        self.timeout = config.get('connection.timeout')
        self.retry_attempts = config.get('connection.retry_attempts')
        self.retry_delay = config.get('connection.retry_delay')
        
        # Test parameters
        self.test_duration = config.get('test.test_duration')
        self.ping_count = config.get('test.ping_count')
        self.packet_size = config.get('test.packet_size')
        self.buffer_size = config.get('test.buffer_size')
        self.display_interval = config.get('test.display_interval')
        
        # Resolve packet size from name (e.g., "1MB" -> 1048576)
        if isinstance(self.packet_size, str):
            size_mapping = {
                '1KB': 1024,
                '10KB': 10240,
                '100KB': 102400,
                '1MB': 1048576,
                '10MB': 10485760
            }
            self.packet_size = size_mapping.get(self.packet_size, 1048576)
        
        # Socket
        self.socket = None
        self._recv_buffer = b''
        
        # Results storage
        self.results = {
            'ping': None,
            'download': None,
            'upload': None
        }
    
    def connect(self):
        """
        Connect to server with retry logic.
        
        Attempts to connect to server multiple times before giving up.
        
        Returns:
            bool: True if successful, False otherwise
            
        Raises:
            SystemExit: If all connection attempts fail
        """
        for attempt in range(self.retry_attempts):
            try:
                print(f"\n[Attempt {attempt + 1}/{self.retry_attempts}] "
                      f"Connecting to {self.server_host}:{self.server_port}...")
                
                self.socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
                self.socket.settimeout(self.timeout)
                self.socket.connect((self.server_host, self.server_port))
                
                print("✓ Connected to server successfully!\n")
                self.logger.info(f"Connected to {self.server_host}:{self.server_port}")
                return True
            
            except socket.timeout:
                print(f"✗ Connection timeout (attempt {attempt + 1})")
                self.logger.warning(f"Connection timeout attempt {attempt + 1}")
            except ConnectionRefusedError:
                print(f"✗ Connection refused (attempt {attempt + 1})")
                self.logger.warning(f"Connection refused attempt {attempt + 1}")
            except OSError as e:
                print(f"✗ Connection error: {e}")
                self.logger.warning(f"Connection error attempt {attempt + 1}: {e}")
            
            if attempt < self.retry_attempts - 1:
                print(f"Retrying in {self.retry_delay} seconds...\n")
                time.sleep(self.retry_delay)
        
        print("✗ Failed to connect to server after all attempts")
        self.logger.error("Failed to connect to server")
        sys.exit(1)
    
    def disconnect(self):
        """Close connection to server."""
        if self.socket:
            try:
                self.socket.send(b'QUIT\n')
                self.socket.close()
            except:
                pass
            self.logger.info("Disconnected from server")
    
    def send_command(self, command):
        """
        Send command to server.
        
        Args:
            command (str): Command to send
            
        Raises:
            ConnectionError: If socket error occurs
        """
        try:
            self.socket.sendall((command + '\n').encode('utf-8'))
        except socket.error as e:
            self.logger.error(f"Failed to send command: {e}")
            raise ConnectionError(f"Failed to send command: {e}")
    
    def receive_response(self, timeout=None):
        """
        Receive a line-based response from the server.
        
        Args:
            timeout (float): Socket timeout in seconds
            
        Returns:
            str: Response from server
            
        Raises:
            ConnectionError: If socket error occurs
        """
        try:
            if timeout is not None:
                old_timeout = self.socket.gettimeout()
                self.socket.settimeout(timeout)
            
            while b'\n' not in self._recv_buffer:
                chunk = self.socket.recv(1024)
                if not chunk:
                    break
                self._recv_buffer += chunk
            
            if timeout is not None:
                self.socket.settimeout(old_timeout)
            
            if b'\n' in self._recv_buffer:
                line, self._recv_buffer = self._recv_buffer.split(b'\n', 1)
            else:
                line = self._recv_buffer
                self._recv_buffer = b''
            
            return line.decode('utf-8', errors='replace').strip()
        except socket.timeout:
            return ''
        except socket.error as e:
            self.logger.error(f"Failed to receive response: {e}")
            raise ConnectionError(f"Failed to receive response: {e}")
    
    def run_ping_test(self):
        """
        Run PING test to measure latency.
        
        Performs multiple ping iterations and calculates:
        - Minimum latency
        - Maximum latency
        - Average latency
        - Jitter (standard deviation of latency samples)
        
        Returns:
            dict: Ping statistics
        """
        print("╔════════════════════════════════════════════════════════════════╗")
        print("║ PING TEST - Measuring Latency                                  ║")
        print("╚════════════════════════════════════════════════════════════════╝\n")
        
        latencies = []
        
        for i in range(self.ping_count):
            try:
                # Create ping message with current timestamp
                timestamp = time.time()
                self.send_command(f"PING {timestamp}")
                
                # Measure round-trip time
                rtt_start = time.time()
                response = self.receive_response(timeout=self.timeout)
                rtt_end = time.time()
                
                # Calculate RTT in milliseconds
                rtt_ms = (rtt_end - rtt_start) * 1000
                latencies.append(rtt_ms)
                
                print(f"  [{i+1}/{self.ping_count}] RTT: {rtt_ms:.2f} ms")
                self.logger.debug(f"Ping {i+1} RTT: {rtt_ms:.2f} ms")
                
                if i < self.ping_count - 1:
                    time.sleep(0.5)
            
            except Exception as e:
                print(f"  ✗ Ping failed: {e}")
                self.logger.error(f"Ping {i+1} failed: {e}")
        
        if latencies:
            ping_stats = {
                'min': min(latencies),
                'max': max(latencies),
                'avg': sum(latencies) / len(latencies),
                'jitter': statistics.stdev(latencies) if len(latencies) > 1 else 0.0,
                'count': len(latencies)
            }
            
            print(f"\n  Min:    {ping_stats['min']:.2f} ms")
            print(f"  Max:    {ping_stats['max']:.2f} ms")
            print(f"  Avg:    {ping_stats['avg']:.2f} ms")
            print(f"  Jitter: {ping_stats['jitter']:.2f} ms\n")
            
            self.results['ping'] = ping_stats
            return ping_stats
        
        return None
    
    def run_download_test(self):
        """
        Run DOWNLOAD test to measure download speed.
        
        Receives random data from server for test_duration seconds
        and measures throughput in Mbps.
        
        Returns:
            dict: Download statistics
        """
        print("╔════════════════════════════════════════════════════════════════╗")
        print("║ DOWNLOAD TEST - Measuring Download Speed                       ║")
        print("╚════════════════════════════════════════════════════════════════╝\n")
        
        try:
            # Initiate download test
            self.send_command(f"START_DOWNLOAD_TEST {self.packet_size}")
            
            # Wait for server ready
            response = self.receive_response(timeout=5)
            if response != "READY":
                raise ConnectionError(f"Unexpected response: {response}")
            
            print("  Test starting...")
            
            stats = SpeedStatistics()
            stats.start_time = time.time()
            
            total_bytes = 0
            last_display = time.time()
            last_bytes = 0
            marker = b'TEST_COMPLETE '
            
            # Receive data for test duration and detect completion marker in the stream
            while True:
                try:
                    data = self.socket.recv(self.buffer_size)
                    if not data:
                        break
                    
                    combined = self._recv_buffer + data
                    marker_pos = combined.find(marker)
                    
                    if marker_pos != -1:
                        # Found the completion marker. Count only payload bytes.
                        total_bytes += marker_pos
                        self._recv_buffer = combined[marker_pos:]
                        break
                    
                    # Preserve possible partial marker at the end of the buffer
                    if len(combined) > len(marker):
                        preserve = combined[-(len(marker) - 1):]
                        total_bytes += len(combined) - len(preserve)
                        self._recv_buffer = preserve
                    else:
                        self._recv_buffer = combined
                    
                    current_time = time.time()
                    elapsed = current_time - stats.start_time
                    
                    # Display progress every display_interval seconds
                    if current_time - last_display >= self.display_interval:
                        interval_bytes = total_bytes - last_bytes
                        interval_time = current_time - last_display
                        stats.add_measurement(interval_bytes, interval_time)
                        
                        current_speed = stats.get_current_speed()
                        avg_speed = stats.get_average_speed()
                        
                        print(f"  [{elapsed:.1f}s] Current: {current_speed:6.2f} Mbps | "
                              f"Average: {avg_speed:6.2f} Mbps | "
                              f"Downloaded: {total_bytes / (1024**2):.1f} MB")
                        
                        last_display = current_time
                        last_bytes = total_bytes
                except socket.timeout:
                    break
            
            stats.end_time = time.time()
            elapsed_time = stats.end_time - stats.start_time
            
            # Receive completion message from buffered control data or socket
            try:
                response = self.receive_response(timeout=2)
                if response.startswith("TEST_COMPLETE"):
                    parts = response.split()
                    if len(parts) > 1:
                        server_bytes = int(parts[1])
                        total_bytes = server_bytes
            except Exception:
                pass
            
            # Calculate final statistics
            if elapsed_time > 0:
                avg_mbps = (total_bytes * 8) / (elapsed_time * 1_000_000)
            else:
                avg_mbps = 0
            
            peak_mbps = stats.get_peak_speed()
            
            download_stats = {
                'avg': avg_mbps,
                'peak': peak_mbps,
                'total_bytes': total_bytes,
                'duration': elapsed_time
            }
            
            print(f"\n  ═══════════════════════════════════════════════════")
            print(f"  Peak Speed:     {peak_mbps:6.2f} Mbps")
            print(f"  Average Speed:  {avg_mbps:6.2f} Mbps")
            print(f"  Data Downloaded: {total_bytes / (1024**2):.1f} MB")
            print(f"  Duration:       {elapsed_time:.2f} seconds\n")
            
            self.results['download'] = download_stats
            return download_stats
        
        except Exception as e:
            print(f"  ✗ Download test failed: {e}")
            self.logger.error(f"Download test failed: {e}")
            return None
    
    def run_upload_test(self):
        """
        Run UPLOAD test to measure upload speed.
        
        Sends random data to server for test_duration seconds
        and measures throughput in Mbps.
        
        Returns:
            dict: Upload statistics
        """
        print("╔════════════════════════════════════════════════════════════════╗")
        print("║ UPLOAD TEST - Measuring Upload Speed                           ║")
        print("╚════════════════════════════════════════════════════════════════╝\n")
        
        try:
            # Initiate upload test
            self.send_command(f"START_UPLOAD_TEST {self.test_duration}")
            
            # Wait for server ready
            response = self.receive_response(timeout=5)
            if response != "READY":
                raise ConnectionError(f"Unexpected response: {response}")
            
            print("  Test starting...")
            
            stats = SpeedStatistics()
            start_time = time.time()
            end_time = start_time + self.test_duration
            
            total_bytes = 0
            last_display = start_time
            last_bytes = 0
            
            # Send random data for test duration
            while time.time() < end_time:
                try:
                    # Generate random data packet
                    data = os.urandom(self.packet_size)
                    
                    # Send data
                    self.socket.sendall(data)
                    total_bytes += len(data)
                    
                    current_time = time.time()
                    elapsed = current_time - start_time
                    
                    # Display progress every display_interval seconds
                    if current_time - last_display >= self.display_interval:
                        interval_bytes = total_bytes - last_bytes
                        interval_time = current_time - last_display
                        stats.add_measurement(interval_bytes, interval_time)
                        
                        current_speed = stats.get_current_speed()
                        avg_speed = stats.get_average_speed()
                        
                        print(f"  [{elapsed:.1f}s] Current: {current_speed:6.2f} Mbps | "
                              f"Average: {avg_speed:6.2f} Mbps | "
                              f"Uploaded: {total_bytes / (1024**2):.1f} MB")
                        
                        last_display = current_time
                        last_bytes = total_bytes
                
                except socket.timeout:
                    break
            
            elapsed_time = time.time() - start_time
            
            # Signal completion and receive confirmation
            try:
                self.socket.shutdown(socket.SHUT_WR)
            except OSError:
                pass
            
            try:
                response = self.receive_response(timeout=5)
                if response.startswith("TEST_COMPLETE"):
                    parts = response.split()
                    if len(parts) > 1:
                        server_bytes = int(parts[1])
                        total_bytes = server_bytes
            except Exception:
                pass
            
            # Calculate final statistics
            if elapsed_time > 0:
                avg_mbps = (total_bytes * 8) / (elapsed_time * 1_000_000)
            else:
                avg_mbps = 0
            
            peak_mbps = stats.get_peak_speed()
            
            upload_stats = {
                'avg': avg_mbps,
                'peak': peak_mbps,
                'total_bytes': total_bytes,
                'duration': elapsed_time
            }
            
            print(f"\n  ═══════════════════════════════════════════════════")
            print(f"  Peak Speed:     {peak_mbps:6.2f} Mbps")
            print(f"  Average Speed:  {avg_mbps:6.2f} Mbps")
            print(f"  Data Uploaded:  {total_bytes / (1024**2):.1f} MB")
            print(f"  Duration:       {elapsed_time:.2f} seconds\n")
            
            self.results['upload'] = upload_stats
            return upload_stats
        
        except Exception as e:
            print(f"  ✗ Upload test failed: {e}")
            self.logger.error(f"Upload test failed: {e}")
            return None
    
    def display_final_results(self):
        """Display comprehensive final results in Speedtest.net format."""
        print("\n" + "="*70)
        print("FINAL RESULTS - Internet Speed Test".center(70))
        print("="*70 + "\n")
        
        # Connection info
        print(f"Server:         {self.server_host}:{self.server_port}")
        print(f"Packet Size:    {self.packet_size / 1024:.0f} KB")
        print(f"Test Duration:  {self.test_duration} seconds")
        print()
        
        # Ping results
        if self.results['ping']:
            ping = self.results['ping']
            print("┌─ Latency ─────────────────────────────────────────────────────────┐")
            print(f"│  Minimum:        {ping['min']:8.2f} ms                                  │")
            print(f"│  Maximum:        {ping['max']:8.2f} ms                                  │")
            print(f"│  Average:        {ping['avg']:8.2f} ms                                  │")
            print(f"│  Jitter:         {ping['jitter']:8.2f} ms                                  │")
            print(f"│  Samples:        {ping['count']:8d}                                      │")
            print("└───────────────────────────────────────────────────────────────────┘\n")
        
        # Download results
        if self.results['download']:
            dl = self.results['download']
            print("┌─ Download Speed ──────────────────────────────────────────────────┐")
            print(f"│  Peak:           {dl['peak']:8.2f} Mbps                            │")
            print(f"│  Average:        {dl['avg']:8.2f} Mbps                            │")
            print(f"│  Data:           {dl['total_bytes'] / (1024**2):8.1f} MB                            │")
            print(f"│  Duration:       {dl['duration']:8.2f} seconds                      │")
            print("└───────────────────────────────────────────────────────────────────┘\n")
        
        # Upload results
        if self.results['upload']:
            ul = self.results['upload']
            print("┌─ Upload Speed ────────────────────────────────────────────────────┐")
            print(f"│  Peak:           {ul['peak']:8.2f} Mbps                            │")
            print(f"│  Average:        {ul['avg']:8.2f} Mbps                            │")
            print(f"│  Data:           {ul['total_bytes'] / (1024**2):8.1f} MB                            │")
            print(f"│  Duration:       {ul['duration']:8.2f} seconds                      │")
            print("└───────────────────────────────────────────────────────────────────┘\n")
        
        # Summary
        print("┌─ SUMMARY ─────────────────────────────────────────────────────────┐")
        if self.results['ping']:
            print(f"│  Ping:           {self.results['ping']['avg']:8.2f} ms                              │")
        if self.results['download']:
            print(f"│  Download:       {self.results['download']['avg']:8.2f} Mbps                          │")
        if self.results['upload']:
            print(f"│  Upload:         {self.results['upload']['avg']:8.2f} Mbps                          │")
        print("└───────────────────────────────────────────────────────────────────┘\n")
        
        print("="*70 + "\n")
    
    def run_all_tests(self):
        """
        Run complete speed test suite.
        
        Executes ping, download, and upload tests in sequence.
        """
        try:
            self.connect()
            
            print("\n" + "╔" + "═"*68 + "╗")
            print("║ " + "Internet Speed Test Client - Complete Test Suite".center(66) + " ║")
            print("╚" + "═"*68 + "╝\n")
            
            # Run tests in sequence
            self.run_ping_test()
            self.run_download_test()
            self.run_upload_test()
            
            # Display final results
            self.display_final_results()
            
            self.logger.info("All tests completed successfully")
        
        except KeyboardInterrupt:
            print("\n\nTests interrupted by user")
            self.logger.info("Tests interrupted by user")
        except Exception as e:
            print(f"\nFatal error: {e}")
            self.logger.error(f"Fatal error: {e}")
        finally:
            self.disconnect()
 
 
# ============================================================================
# MAIN ENTRY POINT
# ============================================================================
 
def main():
    """Main entry point for client application."""
    try:
        # Load configuration
        config = ClientConfig()
        
        # Create and run client
        client = SpeedTestClient(config)
        client.run_all_tests()
    
    except KeyboardInterrupt:
        print("\n\nClient interrupted by user")
    except SystemExit:
        pass
    except Exception as e:
        print(f"Error: {e}")
        sys.exit(1)
 
 
if __name__ == '__main__':
    main()
 