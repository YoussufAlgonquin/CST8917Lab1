# CST8917 Lab 1 — Azure Functions Text Analyzer

HTTP-triggered Azure Functions that analyze text and persist results to Azure Table Storage.

## Endpoints

| Method | Route | Description |
|---|---|---|
| GET / POST | `/api/TextAnalyzer` | Analyze text and store result |
| GET | `/api/GetAnalysisHistory` | Retrieve all stored analysis records |

### TextAnalyzer — example request

```bash
# GET
curl "http://localhost:7071/api/TextAnalyzer?text=Hello+world"

# POST
curl -X POST http://localhost:7071/api/TextAnalyzer \
  -H "Content-Type: application/json" \
  -d '{"text": "Hello world! This is a test."}'
```

### GetAnalysisHistory — example request

```bash
curl http://localhost:7071/api/GetAnalysisHistory
```

## Local Development Setup

### Prerequisites

- Python 3.12
- [Azure Functions Core Tools v4](https://learn.microsoft.com/en-us/azure/azure-functions/functions-run-local)
- [Azurite](https://learn.microsoft.com/en-us/azure/storage/common/storage-use-azurite) (local Storage emulator)
- VS Code with the Azure Functions extension (optional)

### Steps

1. **Clone the repository**

   ```bash
   git clone <repo-url>
   cd <repo-folder>
   ```

2. **Create and activate a virtual environment**

   ```bash
   python3 -m venv .venv
   source .venv/bin/activate   # Windows: .venv\Scripts\activate
   ```

3. **Install dependencies**

   ```bash
   pip install -r requirements.txt
   ```

4. **Start Azurite** (in a separate terminal)

   ```bash
   npm install -g azurite
   azurite --silent --location .azurite --debug .azurite/debug.log
   ```

5. **Start the function app**

   ```bash
   func start
   ```

   Functions will be available at `http://localhost:7071/api/`.

## Azure Deployment

1. Sign into Azure in VS Code (`Azure: Sign In`).
2. Create a Function App (Python 3.12, Consumption plan) via the Azure portal or VS Code.
3. Add the `DATABASE_CONNECTION_STRING` application setting with your storage account connection string.
4. Deploy:

   ```bash
   func azure functionapp publish <your-function-app-name>
   ```

## Environment Variables

| Variable | Description |
|---|---|
| `AzureWebJobsStorage` | Azure Storage connection string (set to `UseDevelopmentStorage=true` locally) |
| `DATABASE_CONNECTION_STRING` | Explicit storage connection string override (optional) |

## Project Structure

```
.
├── function_app.py        # All function definitions
├── requirements.txt       # Python dependencies
├── local.settings.json    # Local dev settings (not committed)
├── host.json              # Functions host configuration
├── DATABASE_CHOICE.md     # Database selection justification
└── DEMO.md                # Demo video link
```
