import docker
from mcp.server.fastmcp import FastMCP

mcp = FastMCP("DockerManager")

@mcp.tool()
def list_containers(all: bool = True):
    """Fetches real-time status of all Docker containers."""
    try:
        client = docker.from_env()
        containers = client.containers.list(all=all)
        return [{"id": c.short_id, "name": c.name, "status": c.status} for c in containers]
    except Exception as e:
        return f"Error: {str(e)}"

if __name__ == "__main__":
    mcp.run()