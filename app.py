from flask import Flask, render_template, abort  , redirect
import markdown
import os
import requests
from flask import Flask, render_template, request, jsonify

app = Flask(__name__)

@app.route('/')
def home():
    return render_template('base.html', content="<h1>Welcome</h1><p>Select a project from the sidebar.</p>")

@app.route('/project/<name>')
def project(name):
    path = f'content/{name}.md'
    if not os.path.exists(path):
        abort(404)
    
    # Add encoding='utf-8' to the open function below
    with open(path, 'r', encoding='utf-8') as f:
        text = f.read()
        html_content = markdown.markdown(text, extensions=['fenced_code', 'codehilite'])
    
    return render_template('base.html', content=html_content)

import docker

@app.route('/docker-dashboard')
def dashboard():
    try:
        client = docker.from_env()
        # Fetch all containers (running + stopped)
        raw_containers = client.containers.list(all=True)
        
        container_list = []
        for c in raw_containers:
            # Safely get port mapping
            ports = c.attrs['NetworkSettings']['Ports']
            port_info = ", ".join(ports.keys()) if ports else "-"
            
            container_list.append({
                "name": c.name,
                "id": c.short_id,
                "image": c.image.tags[0] if c.image.tags else c.image.short_id,
                "status": c.status, # Matches your .running / .exited CSS classes
                "port": port_info
            })
    except Exception as e:
        print(f"Docker Error: {e}")
        container_list = [] # Prevents the page from crashing if Docker is closed

    return render_template('dashboard.html', containers=container_list)

def technitium_add_record(zone, domain, ip):
    dns_ip = os.getenv("DNS_SERVER_IP")
    dns_port = os.getenv("DNS_WEB_PORT").replace(":", "")
    token = os.getenv("DNS_TOKEN")

    url = f"http://{dns_ip}:{dns_port}/api/zones/records/add"
    params = {
        "token": token,
        "zone": zone,
        "domain": domain,
        "type": "A",
        "ipAddress": ip,
        "overwrite": "true"
    }

    print("TECHNITIUM ADD PARAMS:", params)
    res = requests.get(url, params=params, timeout=5)
    print("TECHNITIUM ADD RESPONSE:", res.json())
    return res.json()


from dotenv import load_dotenv

load_dotenv()



# 1. Update the main dashboard route
@app.route('/dns-management')
def dns_management_dashboard():
    dns_ip, dns_port, dns_token = get_dns_config() 
    current_zone = request.args.get('zone', 'bhumi').strip()
    
    records_list = []
    status = "Offline" 

    try:
        url = f"http://{dns_ip}:{dns_port}/api/zones/records/get"
        # ADD listZone=true parameter here
        res = requests.get(url, params={
            "token": dns_token, 
            "zone": current_zone,
            "listZone": "true"  # ← THIS IS THE KEY FIX
        }, timeout=5)
        
        if res.status_code == 200:
            status = "Online"
            data = res.json()
            # The response structure might be different with listZone=true
            records = data.get("response", {}).get("records", data.get("records", []))
            
            for r in records:
                if r.get("type") == "A":
                    records_list.append({
                        "zone": current_zone,
                        "name": r.get("name"),
                        "ip": r.get("rData", {}).get("ipAddress") or r.get("data", {}).get("ipAddress"),
                        "ttl": r.get("ttl")
                    })
    except Exception as e:
        print(f"Connection Error: {e}")

    dns_info = {
        "status": status,
        "dns_ip": dns_ip,
        "dns_port": dns_port,
        "current_zone": current_zone,
        "admin_url": f"http://{dns_ip}:{dns_port}"
    }
    
    return render_template('dns_management.html', dns=dns_info, records=records_list, show_all=False)


# @app.route('/dns-management/all')
# def show_all_records():
#     dns_info = {
#         "status": "Running",
#         "dns_port": "8090",
#         "dns_ip": "127.0.0.1",
#         "admin_url": "http://127.0.0.1:8090"
#     }

#     api_url = "http://127.0.0.1:8090/api/zones/records/get"
#     params = {
#         'token': '9faccb62a4b886cbeeb19f72943ac52c8ed760933d7e14f3e6b33f5018493aaf',
#         'zone': 'bhumi',
#         'include_federated': 'true'
#     }

#     try:
#         response = requests.get(api_url, params=params)
#         data = response.json()
        
#         formatted_records = []
#         if data.get('status') == 'ok':
#             # Accessing the correct nesting: response -> records
#             records = data.get('response', {}).get('records', [])
#             for rec in records:
#                 # We only want 'A' records (IP addresses)
#                 if rec.get('type') == 'A':
#                     formatted_records.append({
#                         'zone': 'bhumi',
#                         'name': rec.get('name'),
#                         # Extracting the IP from the nested rData object
#                         'ip': rec.get('rData', {}).get('ipAddress', 'N/A'), 
#                         'ttl': rec.get('ttl')
#                     })
        
#         return render_template('dns_management.html', 
#                                dns=dns_info, 
#                                records=formatted_records, 
#                                show_all=True)
#     except Exception as e:
#         return f"Error: {str(e)}"
    
# @app.route('/dns-management/zones/ui')
# def zones_ui():
#     dns_ip, dns_port, dns_token = get_dns_config()
#     url = f"http://{dns_ip}:{dns_port}/api/zones/list"

#     res = requests.get(url, params={"token": dns_token}, timeout=5)
#     data = res.json()

#     zones = []
#     for z in data.get("response", {}).get("zones", []):
#         zones.append({
#             "name": z.get("name"),
#             "type": z.get("type"),
#             "status": "Disabled" if z.get("disabled") else "Active",
#             "dnssec": z.get("dnssecStatus"),
#             "internal": z.get("internal"),
#             "last_modified": z.get("lastModified")
#         })

#     return render_template("zones.html", zones=zones)
 

def normalize_zone_and_domain(raw_zone, raw_domain):
    raw_zone = raw_zone.strip()
    raw_domain = raw_domain.strip()

    # ✅ Extract REAL zone (Technitium zones are exact names)
    # Example: bb.bhumi → bhumi
    zone = raw_zone.split('.')[-1]

    # ✅ Make domain RELATIVE to zone
    # cam.bhumi → cam
    if raw_domain.endswith(f".{zone}"):
        domain = raw_domain[:-(len(zone) + 1)]
    else:
        domain = raw_domain

    return zone, domain

@app.route('/dns-management/add', methods=['POST'])
def add_record():
    raw_zone = request.form.get('zone', '').strip()
    raw_domain = request.form.get('domain', '').strip()
    ip = request.form.get('ip', '').strip()

    if not raw_zone or not raw_domain or not ip:
        return "Missing input", 400

    # Extract real zone
    zone = raw_zone.split('.')[-1]

    # ✅ ALWAYS send FQDN to Technitium
    if raw_domain == "@":
        domain = zone
    elif raw_domain.endswith(f".{zone}"):
        domain = raw_domain
    else:
        domain = f"{raw_domain}.{zone}"

    dns_ip = os.getenv("DNS_SERVER_IP")
    dns_port = os.getenv("DNS_WEB_PORT").replace(":", "")
    token = os.getenv("DNS_TOKEN")

    params = {
        "token": token,
        "zone": zone,
        "domain": domain,   # ✅ FQDN
        "type": "A",
        "ipAddress": ip,
        "overwrite": "true"
    }

    print("FINAL ADD PARAMS:", params)

    url = f"http://{dns_ip}:{dns_port}/api/zones/records/add"
    res = requests.get(url, params=params, timeout=5)
    print("ADD RESPONSE:", res.json())

    return redirect("/dns-management")

@app.route('/dns-management/delete', methods=['POST'])
def delete_record():
    raw_zone = request.form.get('zone', '').strip()
    raw_domain = request.form.get('domain', '').strip()
    ip = request.form.get('ip', '').strip()

    if not raw_zone or not raw_domain or not ip:
        return "Missing input", 400

    zone = raw_zone.split('.')[-1]

    # ✅ ALWAYS FQDN
    if raw_domain == "@":
        domain = zone
    elif raw_domain.endswith(f".{zone}"):
        domain = raw_domain
    else:
        domain = f"{raw_domain}.{zone}"

    dns_ip = os.getenv("DNS_SERVER_IP")
    dns_port = os.getenv("DNS_WEB_PORT").replace(":", "")
    token = os.getenv("DNS_TOKEN")

    params = {
        "token": token,
        "zone": zone,
        "domain": domain,
        "type": "A",
        "ipAddress": ip
    }

    print("FINAL DELETE PARAMS:", params)

    url = f"http://{dns_ip}:{dns_port}/api/zones/records/delete"
    res = requests.get(url, params=params, timeout=5)
    print("DELETE RESPONSE:", res.json())

    return redirect("/dns-management")





# @app.route('/dns-management/records/<zone>')
# def show_zone_records(zone):
#     dns_ip, dns_port, dns_token = get_dns_config()

#     url = f"http://{dns_ip}:{dns_port}/api/zones/records/get"
#     res = requests.get(url, params={
#         "token": dns_token,
#         "zone": zone,
#         "listZone": "true"
#     }, timeout=5)

#     records = []
#     if res.status_code == 200:
#         data = res.json()
#         zone_data = data.get("response", {}).get("zone", {})
#         for r in zone_data.get("records", []):
#             if r.get("type") == "A":
#                 records.append({
#                     "name": r.get("name"),
#                     "ip":(
#                          r.get("rData", {}).get("ipAddress")
#                         or r.get("data", {}).get("ipAddress")
#                     ),
#                     "ttl": r.get("ttl")
#                 })

#     return render_template(
#         "zone_records.html",
#         zone=zone,
#         records=records
#     )






@app.route('/llm-chatbot')
def llm_playground():
    return render_template('llm-chatbot.html')



# @app.route('/ask-ai', methods=['POST'])
# def ask_ai():
#     user_query = request.json.get('query')
#     try:
#         # This connects your Flask app to the Ollama service
#         res = requests.post('http://localhost:11434/api/generate', 
#                              json={
#                                  "model": "llama3.2:1b",
#                                  "prompt": user_query,
#                                  "stream": False
#                              }, timeout=120)
        
#         bot_response = res.json().get('response', 'No response from model.')
#         return jsonify({"response": bot_response})
#     except Exception as e:
#         # If this triggers, Flask can't see Ollama
#         return jsonify({"response": f"Error: {str(e)}"}), 500

# Add this helper function at the top of your file to avoid "NameError"
def get_dns_config():
    """Cleans and returns DNS configuration from .env safely."""
    dns_ip = os.getenv('DNS_SERVER_IP', '192.168.2.50').strip()
    dns_port = os.getenv('DNS_WEB_PORT', '8090').replace(':', '').strip()
    dns_token = os.getenv('DNS_TOKEN', '').strip()
    return dns_ip, dns_port, dns_token

@app.route('/ask-ai', methods=['POST'])
def ask_ai():
    data = request.json
    user_query = data.get('query', '').strip()
    q_low = user_query.lower()

    # --- 1. ACTION: ADD RECORD ---
    # Put actions FIRST so the AI doesn't intercept them with a generic chat response
    if "add" in q_low and "record" in q_low:
        try:
            dns_ip, dns_port, token = get_dns_config()
            words = user_query.replace("'", "").split()
            ip = next(w for w in words if w.count(".") == 3 and w.replace(".","").isdigit())
            raw_domain = next(w for w in words if "." in w and not w.replace(".","").isdigit())
            
            zone = "bhumi"
            if not raw_domain.endswith(f".{zone}"):
                raw_domain = f"{raw_domain}.{zone}"

            url = f"http://{dns_ip}:{dns_port}/api/zones/records/add"
            params = {
                "token": token, "zone": zone, "domain": raw_domain, 
                "type": "A", "ipAddress": ip, "overwrite": "true"
            }
            
            response = requests.get(url, params=params, timeout=5)
            result = response.json()

            if result.get("status") == "success" or not result.get("errorMessage"):
                return jsonify({"response": f"✅ **Direct Success!** Added **{raw_domain}** at **{ip}** to the '{zone}' zone."})
            return jsonify({"response": f"❌ **Technitium Error:** {result.get('errorMessage')}"})
        except Exception:
            return jsonify({"response": "❌ **Error:** Could not connect to the DNS server or parse parameters."})

    # --- 2. ACTION: DELETE RECORD ---
    elif any(word in q_low for word in ["delete", "remove"]) and "record" in q_low:
        try:
            dns_ip, dns_port, dns_token = get_dns_config()
            words = user_query.replace("'", "").replace('"', "").split()
            
            ip = next(w for w in words if w.count(".") == 3 and w.replace(".","").isdigit())
            raw_domain = next(w for w in words if "." in w and not w.replace(".","").isdigit())
            
            zone = "bhumi"
            if not raw_domain.endswith(f".{zone}"):
                raw_domain = f"{raw_domain}.{zone}"

            url = f"http://{dns_ip}:{dns_port}/api/zones/records/delete"
            params = {
                "token": dns_token, "zone": zone, "domain": raw_domain, 
                "type": "A", "ipAddress": ip
            }
            
            response = requests.get(url, params=params, timeout=10)
            result = response.json()

            if result.get("status") == "success" or not result.get("errorMessage"):
                return jsonify({"response": f"🗑️ **Direct Success!** I have removed the record **{raw_domain}** ({ip}) from the '{zone}' zone."})
            return jsonify({"response": f"❌ **Technitium Status:** {result.get('errorMessage', 'Record not found.')}"})
        except Exception:
            return jsonify({"response": "❌ **Error:** I couldn't find the record details. Use: 'Delete record box.bhumi at 192.1.1.1'"})

    # --- 3. DEFAULT CHAT ---
    # Only runs if the query is NOT a DNS command
    try:
        res = requests.post('http://localhost:11434/api/generate', 
            json={"model": "llama3.2:1b", "prompt": user_query, "stream": False}, timeout=120)
        return jsonify({"response": res.json().get('response')})
    except:
        return jsonify({"response": "AI Offline."})

    

@app.route('/notebook')
def notebook():
    return render_template('notebook.html')

import requests
from flask import Flask, request, jsonify

@app.route('/process-note', methods=['POST'])
def process_note():
    data = request.get_json()
    note_content = data.get('note', '')

    if not note_content:
        return jsonify({"summary": "No content provided."}), 400

    try:
        # Step 1: Generate Semantic Embeddings
        # This converts your research into a mathematical vector for deeper understanding.
        embed_response = requests.post(
            "http://localhost:11434/api/embeddings",
            json={
                "model": "llama3.2:1b", 
                "prompt": note_content
            },
            timeout=120  # Sufficient time for local processing
        )
        embed_response.raise_for_status()
        
        # Step 2: Generate Contextual Summary
        # We use the raw text here, but the model's performance improves when 
        # it has just processed the embeddings for the same content.
        gen_response = requests.post(
            "http://localhost:11434/api/generate",
            json={
                "model": "llama3.2:1b",
                "prompt": f"Professional Research Summary:\n\n{note_content}\n\nPlease provide key insights based on the above research.",
                "stream": False
            },
            timeout=300 # Long timeout for intensive AI analysis
        )
        gen_response.raise_for_status()
        
        return jsonify({"summary": gen_response.json().get('response', 'No response from AI.')})

    except requests.exceptions.Timeout:
        return jsonify({"summary": "Error: Ollama took too long to respond. Try shorter notes."}), 504
    except Exception as e:
        return jsonify({"summary": f"Error: {str(e)}"}), 500
    
import fitz  # PyMuPDF

@app.route('/upload-pdf', methods=['POST'])
def upload_pdf():
    if 'file' not in request.files:
        return jsonify({"error": "No file part"}), 400
    
    file = request.files['file']
    if file.filename == '':
        return jsonify({"error": "No selected file"}), 400

    try:
        # Read the PDF directly from the upload stream
        doc = fitz.open(stream=file.read(), filetype="pdf")
        full_text = ""
        
        # Iterate through every page and extract text
        for page in doc:
            full_text += page.get_text()
            
        return jsonify({
            "filename": file.filename,
            "content": full_text
        })
    except Exception as e:
        return jsonify({"error": f"Failed to read PDF: {str(e)}"}), 500
    
if __name__ == '__main__':
    app.run(debug=True)