retrieve_data_tool = {
    "type": "function",
    "name": "retrieve_data",
    "description": "Retrieve relevant information from a document to help answer questions.",
    "parameters": {
        "type": "object",
        "properties": {
            "query": {
                "type": "string",
                "description": "The user's question or information to search for in the document."
            }
        },
        "required": ["query"]
    }
}