"""
Web-based Device Setup Page
"""
from fastapi.responses import HTMLResponse

def get_setup_page(request):
    """Beautiful setup page with auto-download"""
    
    # Get server URL from request
    server_url = str(request.base_url).rstrip('/')
    
    html = f"""
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>DevOps AI Coach - Add Device</title>
    <style>
        * {{ margin: 0; padding: 0; box-sizing: border-box; }}
        body {{
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            min-height: 100vh;
            display: flex;
            justify-content: center;
            align-items: center;
            padding: 20px;
        }}
        .container {{
            background: white;
            border-radius: 20px;
            box-shadow: 0 20px 60px rgba(0,0,0,0.3);
            max-width: 800px;
            width: 100%;
            padding: 40px;
        }}
        h1 {{ color: #667eea; font-size: 2.5em; margin-bottom: 10px; }}
        .download-btn {{
            display: inline-block;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            padding: 15px 40px;
            border-radius: 50px;
            text-decoration: none;
            font-size: 1.2em;
            font-weight: bold;
            margin: 20px 10px;
            box-shadow: 0 4px 15px rgba(102, 126, 234, 0.4);
        }}
        .code-block {{
            background: #1e1e1e;
            color: #d4d4d4;
            padding: 15px;
            border-radius: 8px;
            font-family: 'Courier New', monospace;
            overflow-x: auto;
            margin: 10px 0;
        }}
    </style>
</head>
<body>
    <div class="container">
        <h1>🚀 DevOps AI Coach</h1>
        <p>Add a New Device to Your Monitoring Fleet</p>
        <br>
        <p><strong>Central Server:</strong> <code>{server_url}</code></p>
        <br>
        <center>
            <a href="/download/agent" class="download-btn" download="devops_agent.py">
                📥 Download Agent
            </a>
        </center>
        <br>
        <h2>Quick Setup:</h2>
        <div class="code-block">python3 devops_agent.py {server_url}</div>
        <br>
        <h2>One-Liner Install:</h2>
        <div class="code-block">curl {server_url}/download/agent -o devops_agent.py && python3 devops_agent.py {server_url}</div>
        <br>
        <center>
            <a href="/docs" class="download-btn">📊 API Docs</a>
            <a href="/devices" class="download-btn">💻 View Devices</a>
        </center>
    </div>
</body>
</html>
    """
    return HTMLResponse(content=html)
