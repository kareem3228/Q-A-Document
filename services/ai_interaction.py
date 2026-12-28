from prompts.document_retrieval import DOCUMENT_DATA_RETRIEVAL_PROMPT
from tools.document_definition import retrieve_data_tool
from config.ai_api import client
from google.genai import errors
import httpx
import asyncio
from google.genai._gaos.lib.compat_errors import (APIConnectionError,NotFoundError,APITimeoutError)
async def get_interaction(user_preference:str,promt:str,fallback_model:str,model:str,previous_interaction_id:str|None=None,tools:list|None=None):
    for attempt in range(3):
        try:
            interaction=await client.aio.interactions.create(
                model=model,
                system_instruction=promt,
                previous_interaction_id=previous_interaction_id,
                input=user_preference,
                stream=True,
                tools=tools
            )
            
            return interaction,model
        except NotFoundError:
             break
        except errors.APIError as e:
            if e.code not in [408, 429, 500, 502, 503, 504,404]:
                return None
            if attempt==2:
                break
            await asyncio.sleep(1)
        except (httpx.TimeoutException,APITimeoutError):
            if attempt==2:
                break
            await asyncio.sleep(1)
        except APIConnectionError:
            if attempt==2:
                return None
            await asyncio.sleep(1)
    for attempt in range(3):  
        try:
                    interaction=await client.aio.interactions.create(
                    model=fallback_model,
                    system_instruction=promt,
                    input=user_preference,
                    previous_interaction_id=previous_interaction_id,
                    stream=True,
                    tools=tools
                )
                    return interaction,fallback_model
        except (httpx.TimeoutException, APITimeoutError):
            if attempt == 2:
                return None
            await asyncio.sleep(1)


        except errors.APIError as e:
            if e.code not in [408, 429, 500, 502, 503, 504]:
                return None
            if attempt == 2:
                return None
            await asyncio.sleep(1)

        except NotFoundError:
            return None
