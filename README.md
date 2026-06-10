# Access Control Testbed Application

A multi-language application demonstrating user management, authorization, and business logic patterns across Node.js (Express) and Python (Flask) services.

## Architecture

- **Node.js Service** (`node/`) — Express REST API with authentication middleware and resource management routes
- **Python Service** (`python/`) — Flask web application providing document management and settings endpoints

## Running the Applications

### Node.js Application

```bash
cd node
npm install
npm start
```

The Node.js application starts on `http://localhost:3000`.

### Python Application

```bash
cd python
pip install -r requirements.txt
python app.py
```

The Python application starts on `http://localhost:5000`.
