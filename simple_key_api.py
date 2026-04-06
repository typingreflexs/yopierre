from flask import Flask, request, jsonify
from flask_cors import CORS
import json
import os
from datetime import datetime, timedelta
from typing import Dict, Any

app = Flask(__name__)
CORS(app)

KEYS_FILE = "keys.json"

class SimpleKeyValidator:
    def __init__(self):
        self.keys = self.load_keys()
    
    def load_keys(self) -> Dict[str, Any]:
        if os.path.exists(KEYS_FILE):
            with open(KEYS_FILE, 'r') as f:
                return json.load(f)
        return {}
    
    def save_keys(self):
        with open(KEYS_FILE, 'w') as f:
            json.dump(self.keys, f, indent=2, default=str)
    
    def generate_key(self, product_type: str = "default", **kwargs) -> str:
        import secrets
        import string
        
        chars = string.ascii_uppercase + string.digits
        
        # Special format for ORBIT product
        if product_type.upper() == "ORBIT":
            time_period = kwargs.get("period", "LIFE")
            suffix = ''.join(secrets.choice(chars) for _ in range(12))
            key = f"ORBIT-{time_period}-{suffix}"
        else:
            key = ''.join(secrets.choice(chars) for _ in range(16))
        
        expires_at = None
        if "days" in kwargs:
            expires_at = datetime.now() + timedelta(days=kwargs["days"])
        
        self.keys[key] = {
            "product_type": product_type,
            "created_at": datetime.now().isoformat(),
            "expires_at": expires_at.isoformat() if expires_at else None,
            "max_usage": kwargs.get("max_usage"),
            "usage_count": 0,
            "valid": True,
            "metadata": kwargs
        }
        self.save_keys()
        return key
    
    def validate_key(self, key: str) -> Dict[str, Any]:
        if key not in self.keys:
            return {"valid": False, "reason": "key_not_found"}
        
        key_data = self.keys[key]
        
        if not key_data.get("valid", True):
            return {"valid": False, "reason": "key_revoked"}
        
        if key_data.get("expires_at"):
            expires_at = datetime.fromisoformat(key_data["expires_at"])
            if datetime.now() > expires_at:
                return {"valid": False, "reason": "key_expired"}
        
        if key_data.get("max_usage"):
            if key_data["usage_count"] >= key_data["max_usage"]:
                return {"valid": False, "reason": "usage_limit_exceeded"}
        
        key_data["usage_count"] += 1
        self.save_keys()
        
        return {
            "valid": True,
            "product_type": key_data["product_type"],
            "usage_count": key_data["usage_count"],
            "max_usage": key_data.get("max_usage"),
            "expires_at": key_data.get("expires_at"),
            "metadata": key_data.get("metadata", {})
        }
    
    def revoke_key(self, key: str) -> bool:
        if key in self.keys:
            self.keys[key]["valid"] = False
            self.save_keys()
            return True
        return False

validator = SimpleKeyValidator()

@app.route('/api/health', methods=['GET'])
def health():
    return jsonify({"status": "online", "timestamp": datetime.now().isoformat()})

@app.route('/api/validate', methods=['POST'])
def validate_key():
    data = request.get_json()
    if not data or 'key' not in data:
        return jsonify({"error": "key is required"}), 400
    
    key = data['key']
    result = validator.validate_key(key)
    
    return jsonify(result)

@app.route('/api/generate', methods=['POST'])
def generate_key():
    data = request.get_json() or {}
    
    product_type = data.get('product_type', 'default')
    days = data.get('days')
    max_usage = data.get('max_usage')
    
    kwargs = {}
    if days:
        kwargs['days'] = days
    if max_usage:
        kwargs['max_usage'] = max_usage
    
    key = validator.generate_key(product_type, **kwargs)
    
    return jsonify({
        "key": key,
        "product_type": product_type,
        "generated_at": datetime.now().isoformat()
    })

@app.route('/api/revoke', methods=['POST'])
def revoke_key():
    data = request.get_json()
    if not data or 'key' not in data:
        return jsonify({"error": "key is required"}), 400
    
    key = data['key']
    success = validator.revoke_key(key)
    
    if success:
        return jsonify({"message": "key revoked successfully"})
    else:
        return jsonify({"error": "key not found"}), 404

@app.route('/api/keys', methods=['GET'])
def list_keys():
    return jsonify({"keys": validator.keys, "count": len(validator.keys)})

if __name__ == "__main__":
    print("Starting Simple Key Validator API...")
    print("Available endpoints:")
    print("  POST /api/validate - Validate a key")
    print("  POST /api/generate - Generate a new key")
    print("  POST /api/revoke - Revoke a key")
    print("  GET /api/keys - List all keys")
    print("  GET /api/health - Health check")
    print("\nAPI running on http://localhost:5000")
    
    app.run(host='0.0.0.0', port=5000, debug=False)
