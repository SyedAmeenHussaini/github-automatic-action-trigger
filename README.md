# 🚀 GitHub Multi-Repo Staging Trigger API

A FastAPI-powered REST API that triggers GitHub Actions `deploy-staging.yml` workflows across multiple repositories in your organization. Built for seamless deployment automation with support for both local development and AWS Lambda deployment.

---

## ✨ Features

| Feature | Description |
|---------|-------------|
| 🔄 **Multi-Repository Trigger** | Trigger staging workflows for multiple repositories in a single API call |
| 🔐 **API Key Authentication** | Secure endpoints with custom API key validation |
| ☁️ **AWS Lambda Ready** | Deploy seamlessly to AWS Lambda using Mangum adapter |
| 📊 **Detailed Response** | Get per-repository status with success/failure details |
| ✅ **Input Validation** | Comprehensive validation for repositories and API keys |
| 🏥 **Health Check Endpoint** | Built-in health check for monitoring |
| 📝 **OpenAPI Documentation** | Auto-generated Swagger UI at `/docs` |

---

## 📁 Project Structure

```
github-automatic-action-trigger/
├── app.py                  # Main FastAPI application
├── requirements.txt        # Python dependencies
├── lambda_function/        # AWS Lambda deployment package
│   ├── app.py              # Lambda-specific app copy
│   └── ...                 # Bundled dependencies
├── repos.txt               # Repository list (optional)
└── README.md               # This file
```

---

## 🛠️ Installation

### Prerequisites

- Python 3.9+
- GitHub Personal Access Token with `repo` and `workflow` permissions
- (Optional) AWS account for Lambda deployment

### Local Setup

1. **Clone the repository:**
   ```bash
   git clone <repository-url>
   cd github-automatic-action-trigger
   ```

2. **Create virtual environment:**
   ```bash
   python -m venv venv
   
   # Windows
   venv\Scripts\activate
   
   # Linux/macOS
   source venv/bin/activate
   ```

3. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

4. **Configure environment variables:**
   
   Create a `.env` file in the root directory:
   ```env
   GITHUB_TOKEN=your_github_personal_access_token
   VALIDATION_KEY=your_secure_api_key
   ```

5. **Run the server:**
   ```bash
   uvicorn app:app --reload --host 0.0.0.0 --port 8000
   ```

---

## 🔧 Configuration

| Environment Variable | Required | Description |
|---------------------|----------|-------------|
| `GITHUB_TOKEN` | ✅ Yes | GitHub Personal Access Token with `repo` and `workflow` scopes |
| `VALIDATION_KEY` | ✅ Yes | Custom API key for endpoint authentication |
| `AWS_LAMBDA_FUNCTION_NAME` | ❌ No | Auto-set by AWS Lambda (used for environment detection) |

---

## 📡 API Endpoints

### Health Check

```http
GET /
```

**Response:**
```json
{
  "message": "✅ GitHub Multi-Repo Trigger API is up and running!",
  "lambda": false,
  "root_path": ""
}
```

---

### Trigger Staging Workflows

```http
POST /trigger-staging
```

**Headers:**
| Header | Required | Description |
|--------|----------|-------------|
| `x-api-key` | ✅ Yes | Your API authentication key |
| `Content-Type` | ✅ Yes | `application/json` |

**Request Body:**
```json
{
  "repositories": ["xyz-Frontend", "xyz-Backend"]
}
```

**Success Response (200):**
```json
{
  "results": [
    {
      "repository": "xyz-Frontend",
      "status": "✅ Staging workflow triggered successfully",
      "workflow": "deploy-staging.yml",
      "branch": "main"
    },
    {
      "repository": "xyz-Backend",
      "status": "✅ Staging workflow triggered successfully",
      "workflow": "deploy-staging.yml",
      "branch": "main"
    }
  ]
}
```

**Error Responses:**

| Status Code | Description |
|-------------|-------------|
| `400` | Missing or empty `x-api-key` header |
| `401` | Invalid API key |
| `500` | Server misconfiguration (missing env vars) |

---

## 💡 Usage Examples

### cURL

```bash
curl -X POST "http://localhost:8000/trigger-staging" \
  -H "Content-Type: application/json" \
  -H "x-api-key: your_api_key" \
  -d '{"repositories": ["xyz-Frontend", "xyz-Backend"]}'
```

### Python

```python
import httpx

response = httpx.post(
    "http://localhost:8000/trigger-staging",
    headers={
        "x-api-key": "your_api_key",
        "Content-Type": "application/json"
    },
    json={"repositories": ["xyz-Frontend", "xyz-Backend"]}
)
print(response.json())
```

### JavaScript (Fetch)

```javascript
const response = await fetch("http://localhost:8000/trigger-staging", {
  method: "POST",
  headers: {
    "Content-Type": "application/json",
    "x-api-key": "your_api_key"
  },
  body: JSON.stringify({
    repositories: ["xyz-Frontend", "xyz-Backend"]
  })
});
const data = await response.json();
console.log(data);
```

---

## ☁️ AWS Lambda Deployment

The application is designed to work seamlessly with AWS Lambda using the Mangum adapter.

### Deployment Steps

1. **Package dependencies:**
   ```bash
   pip install -r requirements.txt -t lambda_function/
   cp app.py lambda_function/
   cd lambda_function && zip -r ../package.zip .
   ```

2. **Create Lambda function** in AWS Console or via CLI

3. **Configure environment variables** in Lambda:
   - `GITHUB_TOKEN`
   - `VALIDATION_KEY`

4. **Set up API Gateway** to expose the Lambda function

5. **Access via:**
   - Local: `http://localhost:8000/docs`
   - Lambda: `https://<api-gateway-url>/prod/docs`

---

## 🔒 Security Considerations

- **Never commit `.env` files** or expose your tokens
- **Use strong API keys** for `VALIDATION_KEY`
- **Rotate GitHub tokens** periodically
- **Restrict GitHub token scope** to only necessary permissions
- **Use HTTPS** in production environments

---

## 📚 API Documentation

Once the server is running, access the interactive API documentation:

- **Swagger UI:** `http://localhost:8000/docs`
- **ReDoc:** `http://localhost:8000/redoc`

---

## 🐛 Troubleshooting

| Issue | Solution |
|-------|----------|
| `401 Unauthorized` from GitHub | Check if `GITHUB_TOKEN` is valid and has correct permissions |
| `Repository not found` | Verify repository name and organization (`AZTRA-Inc`) |
| `Workflow not found` | Ensure `deploy-staging.yml` exists in the repository |
| `Server misconfiguration` | Set required environment variables (`GITHUB_TOKEN`, `VALIDATION_KEY`) |

---

## 📄 License

This project is licensed under the MIT License.

---

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

---

**Made with ❤️ for AZTRA-Inc**

