# ORBIT Key Validator - Commercial Deployment Guide

## Quick Deployment Options

### 1. Render (Recommended - Free Tier Available)
**Easiest option with built-in SSL and auto-scaling**

1. **Push to GitHub**
   ```bash
   git init
   git add .
   git commit -m "Initial deploy"
   git branch -M main
   git remote add origin https://github.com/yourusername/orbit-key-validator.git
   git push -u origin main
   ```

2. **Deploy on Render**
   - Go to [render.com](https://render.com)
   - Click "New" → "Web Service"
   - Connect your GitHub repository
   - Use the `render.yaml` configuration
   - Deploy!

3. **Your API will be live at**: `https://orbit-key-validator.onrender.com`

### 2. Heroku (Easy Alternative)
**Free tier available, simple deployment**

1. **Install Heroku CLI**
   ```bash
   npm install -g heroku
   ```

2. **Deploy**
   ```bash
   heroku create orbit-key-validator
   git push heroku main
   ```

3. **Your API will be live at**: `https://orbit-key-validator.herokuapp.com`

### 3. Docker Production (Self-Hosted)
**Full control, best for high traffic**

1. **Build and run**
   ```bash
   docker-compose -f docker-compose.prod.yml up -d
   ```

2. **Setup SSL** (optional but recommended)
   ```bash
   mkdir ssl
   # Add your SSL certificates to ssl/cert.pem and ssl/key.pem
   ```

3. **Your API will be live at**: `https://your-domain.com`

### 4. DigitalOcean App Platform
**Scalable, managed hosting**

1. Create app on [DigitalOcean](https://cloud.digitalocean.com/apps)
2. Connect GitHub repository
3. Use default Python runtime
4. Deploy!

## Production Configuration

### Environment Variables
Set these in your hosting platform:

```bash
PORT=10000
FLASK_ENV=production
```

### Security Recommendations

1. **Use HTTPS** - All platforms provide free SSL
2. **Rate Limiting** - Built into nginx config
3. **API Key Protection** - Consider adding authentication
4. **Regular Backups** - Backup your `keys.json` file

### Monitoring

Check your API health:
```bash
curl https://your-domain.com/api/health
```

Expected response:
```json
{
  "status": "online",
  "timestamp": "2024-01-01T12:00:00"
}
```

## API Usage in Production

### Client Integration

```python
import requests

def validate_orbit_key(key):
    try:
        response = requests.post(
            "https://your-domain.com/api/validate",
            json={"key": key},
            timeout=5
        )
        
        if response.status_code == 200:
            result = response.json()
            return result["valid"], result.get("product_type")
        else:
            return False, "api_error"
            
    except requests.exceptions.RequestException:
        return False, "network_error"

# Usage in your product
is_valid, product_type = validate_orbit_key("ORBIT-7D-5IYBLO1QDZCDXQXL")
if is_valid:
    print("✅ Valid ORBIT key - Grant access")
else:
    print("❌ Invalid key - Reject access")
```

### Error Handling

```python
def handle_validation_response(result):
    if result["valid"]:
        # Grant access based on product type
        if result["product_type"] == "orbit":
            return grant_orbit_access(result)
    else:
        # Handle different error types
        reason = result.get("reason", "unknown")
        if reason == "key_not_found":
            return error_response("Key not found")
        elif reason == "key_expired":
            return error_response("Key expired")
        elif reason == "usage_limit_exceeded":
            return error_response("Usage limit exceeded")
        else:
            return error_response("Invalid key")
```

## Scaling Considerations

### High Traffic
- Use Redis for key storage instead of JSON files
- Add load balancer
- Implement caching

### Multiple Products
- Extend the API for additional product types
- Use database instead of file storage

### Analytics
- Add usage tracking
- Monitor validation requests
- Generate reports

## Support

For deployment issues:
1. Check logs in your hosting platform
2. Verify API health endpoint
3. Test with provided client examples
4. Monitor key validation requests

## Commercial Features Included

✅ **Persistent Key Storage**
✅ **Automatic Expiration**  
✅ **Usage Tracking**
✅ **Professional Key Format**
✅ **REST API**
✅ **Health Monitoring**
✅ **Production Ready**
✅ **SSL Support**
✅ **Rate Limiting**
✅ **Error Handling**

Your ORBIT key validator is now ready for commercial deployment!
