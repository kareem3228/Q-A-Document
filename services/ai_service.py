from dotenv import load_dotenv
import json
from fastapi import HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from services.ai_interaction import get_interaction
import traceback
from tools.document_tool import retrieve_data
from tools.document_definition import retrieve_data_tool
from prompts.document_retrieval import DOCUMENT_DATA_RETRIEVAL_PROMPT,FINAL_ANSWER_PROMPT
from collections.abc import Callable
async def get_assistance_gemini(user_query:str,session:AsyncSession,on_retrieval:Callable[[list[str]],None]|None=None):
    result=await get_interaction(user_preference=user_query,model="gemini-3.5-flash-lite",fallback_model="gemini-3.1-flash-lite",tools=[retrieve_data_tool],promt=DOCUMENT_DATA_RETRIEVAL_PROMPT)
    if result is None:
        yield "AI service is currently unavailable. Please try again later."
        return
    interaction,used_model=result
    print("1st interaction model:", used_model)

    tool_call=None
    arguments=""
    interaction_id=None
    async for event in interaction:
        if event.event_type== "step.start":
            if event.step.type=="function_call":
                tool_call=event.step
        elif event.event_type=="interaction.created":
            interaction_id=event.interaction.id
        elif event.event_type=="step.delta":
            if event.delta.type == "text":
                yield(event.delta.text)
            elif event.delta.type=="arguments_delta":
                arguments+=event.delta.arguments
        elif event.event_type=="error":
            yield "there was an error during the stream"
            return
            
    if tool_call:
        print("tool_call:", tool_call.name, arguments)
        arguments=json.loads(arguments)
        if tool_call.name == "retrieve_data":
            print("retrieve data tool used")
            try:
                result= await retrieve_data(query=arguments["query"],session=session)
                if on_retrieval is not  None:
                    on_retrieval(result)
                formatted_result="\n\n".join(result)
            except ValueError:
                yield "no docs found to retrieve data from"
                raise
            except Exception:
                yield "Sorry, I couldn't retrieve information from the document right now."
                
                traceback.print_exc()
                raise

        final_input = f"Question: {user_query}\n\nRetrieved context:\n{formatted_result}"
        tool_result=await get_interaction(model="gemini-3.5-flash-lite",user_preference=final_input,fallback_model="gemini-3.1-flash-lite",promt=FINAL_ANSWER_PROMPT)
        if tool_result is None:
            yield "AI service is currently unavailable. Please try again later."
            return
        interaction,used_model=tool_result
        second_input_tokens=None
        second_output_tokens=None
        async for event in interaction:
            print("2nd event:", event.event_type, getattr(getattr(event, "delta", None), "type", None))
            if event.event_type == "step.delta" and event.delta.type == "text":
                yield(event.delta.text)
            elif event.event_type=="error":
                yield "there was an error during the stream"
                return