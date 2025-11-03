#!/usr/bin/env python3
import csv
import requests
import json
from typing import Dict, List, Optional
import argparse
import sys
import os

DEFAULT_API_URL = os.getenv('C1_WS_API_URL', 'https://workload.us-1.cloudone.trendmicro.com')
DEFAULT_API_KEY = os.getenv('C1_WS_API_KEY')


class TrendMicroWorkloadSecurity:
    """Client for interacting with Trend Micro Cloud One Workload Security API"""
    
    def __init__(self, api_url: str, api_secret_key: str, api_version: str = "v1"):
        """
        Initialize the API client
        
        Args:
            api_url: The base URL for the Cloud One Workload Security API
                    (e.g., "https://workload.us-1.cloudone.trendmicro.com")
            api_secret_key: Your API secret key
            api_version: API version to use (default: v1)
        """
        self.api_url = api_url.rstrip('/')
        self.api_secret_key = api_secret_key
        self.api_version = api_version
        self.headers = {
            'api-secret-key': self.api_secret_key,
            'api-version': self.api_version,
            'Content-Type': 'application/json'
        }
    
    def list_computers(self, hostname_filter: Optional[str] = None) -> List[Dict]:
        """
        Retrieve list of computers from the API
        
        Args:
            hostname_filter: Optional hostname to filter by
            
        Returns:
            List of computer dictionaries
        """
        endpoint = f"{self.api_url}/api/computers"
        
        try:
            response = requests.get(endpoint, headers=self.headers)
            response.raise_for_status()
            
            data = response.json()
            computers = data.get('computers', [])
            
            # Filter by hostname if provided
            if hostname_filter:
                computers = [c for c in computers if c.get('hostName', '').lower() == hostname_filter.lower()]
            
            return computers
            
        except requests.exceptions.RequestException as e:
            print(f"Error fetching computers: {e}")
            if hasattr(e.response, 'text'):
                print(f"Response: {e.response.text}")
            return []
    
    def modify_computer(self, computer_id: int, firewall_state: str = "on") -> bool:
        """
        Modify computer settings to enable/disable firewall
        
        Args:
            computer_id: The ID of the computer to modify
            firewall_state: State to set firewall to ("on" or "off")
            
        Returns:
            True if successful, False otherwise
        """
        endpoint = f"{self.api_url}/api/computers/{computer_id}"
        
        payload = {
            'firewall': {
                'state': firewall_state
            }
        }
        
        try:
            response = requests.post(endpoint, headers=self.headers, json=payload)
            response.raise_for_status()
            return True
            
        except requests.exceptions.RequestException as e:
            print(f"Error modifying computer {computer_id}: {e}")
            if hasattr(e, 'response') and hasattr(e.response, 'text'):
                print(f"Response: {e.response.text}")
            return False


def read_hostnames_from_csv(csv_file: str) -> List[str]:
    """
    Read hostnames from a CSV file
    
    Args:
        csv_file: Path to the CSV file
        
    Returns:
        List of hostnames
    """
    hostnames = []
    try:
        with open(csv_file, 'r', newline='', encoding='utf-8') as f:
            reader = csv.reader(f)

            # Manually handle an optional header row named 'hostname'
            first_row = next(reader, None)
            if first_row is None:
                print("Error: CSV file is empty")
                return []

            # If first cell equals 'hostname' (case-insensitive), treat as header and skip
            if first_row and first_row[0].strip().lower() == 'hostname':
                pass
            else:
                # Otherwise process the first row as a hostname value
                if first_row and first_row[0].strip():
                    hostnames.append(first_row[0].strip())

            # Continue with remaining rows
            for row in reader:
                if row and row[0].strip():
                    hostnames.append(row[0].strip())
        
        print(f"Successfully read {len(hostnames)} hostnames from {csv_file}")
        return hostnames
        
    except FileNotFoundError:
        print(f"Error: File '{csv_file}' not found")
        return []
    except Exception as e:
        print(f"Error reading CSV file: {e}")
        return []


def find_computer_id(client: TrendMicroWorkloadSecurity, hostname: str) -> Optional[int]:
    """
    Find the computer ID for a given hostname
    
    Args:
        client: The API client
        hostname: Hostname to search for
        
    Returns:
        Computer ID if found, None otherwise
    """
    computers = client.list_computers(hostname_filter=hostname)
    
    if not computers:
        return None
    
    # Return the first matching computer ID
    return computers[0].get('ID')


def enable_firewall_on_hostnames(csv_file: str, api_url: str, api_secret_key: str, dry_run: bool = False):
    """
    Main function to enable firewall on computers based on hostnames in CSV
    
    Args:
        csv_file: Path to CSV file containing hostnames
        api_url: Cloud One Workload Security API URL
        api_secret_key: API secret key
        dry_run: If True, only print what would be done without making changes
    """
    print("="*80)
    print("Trend Micro Cloud One Workload Security - Firewall Enabler")
    print("="*80)
    
    if dry_run:
        print("DRY RUN MODE - No changes will be made")
        print("-"*80)
    
    # Read hostnames from CSV
    hostnames = read_hostnames_from_csv(csv_file)
    if not hostnames:
        print("No hostnames found in CSV file. Exiting.")
        return
    
    # Initialize API client
    client = TrendMicroWorkloadSecurity(api_url, api_secret_key)
    
    # Process each hostname
    results = {
        'success': 0,
        'not_found': 0,
        'error': 0
    }
    
    print("\nProcessing hostnames...")
    print("-"*80)
    
    for hostname in hostnames:
        print(f"\nProcessing: {hostname}")
        
        # Find computer ID
        computer_id = find_computer_id(client, hostname)
        
        if not computer_id:
            print(f"  ❌ Computer not found for hostname: {hostname}")
            results['not_found'] += 1
            continue
        
        print(f"  ✓ Found computer ID: {computer_id}")
        
        # Enable firewall
        if dry_run:
            print(f"  [DRY RUN] Would enable firewall on computer ID {computer_id}")
            results['success'] += 1
        else:
            success = client.modify_computer(computer_id, firewall_state="on")
            if success:
                print(f"  ✓ Firewall enabled successfully")
                results['success'] += 1
            else:
                print(f"  ❌ Failed to enable firewall")
                results['error'] += 1
    
    # Print summary
    print("\n" + "="*80)
    print("SUMMARY")
    print("="*80)
    print(f"Total hostnames processed: {len(hostnames)}")
    print(f"✓ Successfully enabled: {results['success']}")
    print(f"⚠ Not found: {results['not_found']}")
    print(f"❌ Errors: {results['error']}")
    print("="*80)


def main():
    """Main entry point"""
    parser = argparse.ArgumentParser(
        description='Enable firewall on Trend Micro Cloud One Workload Security computers based on CSV hostnames',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Enable firewall on computers listed in hostnames.csv
  python enable_firewall.py hostnames.csv --url https://workload.us-1.cloudone.trendmicro.com --key YOUR_API_KEY
  
  # Dry run to see what would be changed
  python enable_firewall.py hostnames.csv --url https://workload.us-1.cloudone.trendmicro.com --key YOUR_API_KEY --dry-run
        """
    )
    
    parser.add_argument('csv_file', help='Path to CSV file containing hostnames')
    parser.add_argument('--url', default=DEFAULT_API_URL, help='Cloud One Workload Security API URL (default from C1_WS_API_URL or https://workload.us-1.cloudone.trendmicro.com)')
    parser.add_argument('--key', default=DEFAULT_API_KEY, help='API Secret Key (or set env C1_WS_API_KEY)')
    parser.add_argument('--dry-run', action='store_true', help='Run without making changes to test')
    parser.add_argument('--version', default='v1', help='API version (default: v1)')
    
    args = parser.parse_args()
    
    # Validate API URL
    if not args.url.startswith('http'):
        print("Error: API URL must start with http:// or https://")
        sys.exit(1)
    
    # Validate API key presence
    if not args.key:
        print("Error: API Secret Key is required. Pass --key or set env C1_WS_API_KEY.")
        sys.exit(1)
    
    enable_firewall_on_hostnames(
        csv_file=args.csv_file,
        api_url=args.url,
        api_secret_key=args.key,
        dry_run=args.dry_run
    )


if __name__ == '__main__':
    main()

