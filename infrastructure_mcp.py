from fastmcp import FastMCP
import requests
import os
from dotenv import load_dotenv

# Initialize
load_dotenv()
mcp = FastMCP("Technitium-DNS-Manager")

# Real Configuration from your environment
DNS_TOKEN = os.getenv("DNS_TOKEN")
# This builds the URL using your custom port 8090
BASE_URL = f"http://192.168.2.50:8090/api"

@mcp.tool()
def resolve_domain(domain_name: str):
    """Real-time DNS lookup for a domain."""
    url = f"{BASE_URL}/dnsClient/resolve"
    params = {
        "token": DNS_TOKEN, 
        "domain": domain_name, 
        "type": "A",
        "server": "127.0.0.1" 
    }
    try:
        response = requests.get(url, params=params, timeout=5)
        return response.json()
    except Exception as e:
        return {"error": f"Connection failed: {str(e)}"}

@mcp.tool()
def add_dns_record(zone_name: str, domain_name: str, ip_address: str):
    """Adds a real A record to your Technitium server."""
    url = f"{BASE_URL}/zones/records/add"
    params = {
        "token": DNS_TOKEN,
        "zone": zone_name,
        "domain": domain_name,
        "type": "A",
        "ipAddress": ip_address,
        "overwrite": "true"
    }
    try:
        response = requests.get(url, params=params, timeout=5)
        return response.json()
    except Exception as e:
        return {"error": str(e)}

@mcp.tool()
def delete_dns_record(zone_name: str, domain_name: str, ip_address: str):
    """Removes a record from your DNS zone."""
    url = f"{BASE_URL}/zones/records/delete"
    params = {
        "token": DNS_TOKEN,
        "zone": zone_name,
        "domain": domain_name,
        "type": "A",
        "ipAddress": ip_address
    }
    try:
        response = requests.get(url, params=params, timeout=5)
        return response.json()
    except Exception as e:
        return {"error": str(e)}

if __name__ == "__main__":
    mcp.run()