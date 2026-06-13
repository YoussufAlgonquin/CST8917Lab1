import azure.functions as func
import logging
import json
import re
import uuid
import os
from datetime import datetime, timezone

from azure.data.tables import TableServiceClient, TableEntity
from azure.core.exceptions import ResourceExistsError

app = func.FunctionApp(http_auth_level=func.AuthLevel.ANONYMOUS)

# ---------------------------------------------------------------------------
# Azure Table Storage helpers
# ---------------------------------------------------------------------------
TABLE_NAME = "analysishistory"


def _get_table_client():
    conn_str = os.environ.get("AzureWebJobsStorage") or os.environ.get("DATABASE_CONNECTION_STRING")
    if not conn_str:
        raise ValueError("Storage connection string not configured")
    service = TableServiceClient.from_connection_string(conn_str)
    try:
        service.create_table(TABLE_NAME)
    except ResourceExistsError:
        pass
    return service.get_table_client(TABLE_NAME)


def _save_analysis(text: str, analysis: dict) -> str:
    client = _get_table_client()
    record_id = str(uuid.uuid4())
    entity: TableEntity = {
        "PartitionKey": "analysis",
        "RowKey": record_id,
        "analyzedAt": datetime.now(timezone.utc).isoformat(),
        "textPreview": text[:200] + "..." if len(text) > 200 else text,
        "wordCount": analysis["wordCount"],
        "characterCount": analysis["characterCount"],
        "characterCountNoSpaces": analysis["characterCountNoSpaces"],
        "sentenceCount": analysis["sentenceCount"],
        "paragraphCount": analysis["paragraphCount"],
        "averageWordLength": analysis["averageWordLength"],
        "longestWord": analysis["longestWord"],
        "readingTimeMinutes": analysis["readingTimeMinutes"],
    }
    client.create_entity(entity=entity)
    return record_id


# ---------------------------------------------------------------------------
# TextAnalyzer
# ---------------------------------------------------------------------------
@app.route(route="TextAnalyzer")
def TextAnalyzer(req: func.HttpRequest) -> func.HttpResponse:
    logging.info("Text Analyzer API was called!")

    text = req.params.get("text")

    if not text:
        try:
            req_body = req.get_json()
            text = req_body.get("text")
        except ValueError:
            pass

    if text:
        words = text.split()
        word_count = len(words)
        char_count = len(text)
        char_count_no_spaces = len(text.replace(" ", ""))
        sentence_count = len(re.findall(r"[.!?]+", text)) or 1
        paragraph_count = len([p for p in text.split("\n\n") if p.strip()])
        reading_time_minutes = round(word_count / 200, 1)
        avg_word_length = round(char_count_no_spaces / word_count, 1) if word_count > 0 else 0
        longest_word = max(words, key=len) if words else ""

        analysis = {
            "wordCount": word_count,
            "characterCount": char_count,
            "characterCountNoSpaces": char_count_no_spaces,
            "sentenceCount": sentence_count,
            "paragraphCount": paragraph_count,
            "averageWordLength": avg_word_length,
            "longestWord": longest_word,
            "readingTimeMinutes": reading_time_minutes,
        }

        record_id = None
        try:
            record_id = _save_analysis(text, analysis)
        except Exception as exc:
            logging.warning("Could not persist analysis: %s", exc)

        response_data = {
            "id": record_id,
            "analysis": analysis,
            "metadata": {
                "analyzedAt": datetime.now(timezone.utc).isoformat(),
                "textPreview": text[:100] + "..." if len(text) > 100 else text,
            },
        }

        return func.HttpResponse(
            json.dumps(response_data, indent=2),
            mimetype="application/json",
            status_code=200,
        )

    instructions = {
        "error": "No text provided",
        "howToUse": {
            "option1": "Add ?text=YourText to the URL",
            "option2": 'Send a POST request with JSON body: {"text": "Your text here"}',
            "example": "https://your-function-url/api/TextAnalyzer?text=Hello world",
        },
    }
    return func.HttpResponse(
        json.dumps(instructions, indent=2),
        mimetype="application/json",
        status_code=400,
    )


# ---------------------------------------------------------------------------
# GetAnalysisHistory
# ---------------------------------------------------------------------------
@app.route(route="GetAnalysisHistory")
def GetAnalysisHistory(req: func.HttpRequest) -> func.HttpResponse:
    logging.info("GetAnalysisHistory API was called!")

    try:
        client = _get_table_client()
        entities = list(client.list_entities())

        records = []
        for e in entities:
            records.append(
                {
                    "id": e.get("RowKey"),
                    "analyzedAt": e.get("analyzedAt"),
                    "textPreview": e.get("textPreview"),
                    "analysis": {
                        "wordCount": e.get("wordCount"),
                        "characterCount": e.get("characterCount"),
                        "characterCountNoSpaces": e.get("characterCountNoSpaces"),
                        "sentenceCount": e.get("sentenceCount"),
                        "paragraphCount": e.get("paragraphCount"),
                        "averageWordLength": e.get("averageWordLength"),
                        "longestWord": e.get("longestWord"),
                        "readingTimeMinutes": e.get("readingTimeMinutes"),
                    },
                }
            )

        records.sort(key=lambda r: r.get("analyzedAt") or "", reverse=True)

        return func.HttpResponse(
            json.dumps({"count": len(records), "history": records}, indent=2),
            mimetype="application/json",
            status_code=200,
        )

    except Exception as exc:
        logging.error("Error retrieving history: %s", exc)
        return func.HttpResponse(
            json.dumps({"error": "Failed to retrieve history", "detail": str(exc)}, indent=2),
            mimetype="application/json",
            status_code=500,
        )
