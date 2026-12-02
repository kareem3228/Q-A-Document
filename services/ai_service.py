from dotenv import load_dotenv
import json
from tools.document_tool import search_books
from fastapi import HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from services.ai_interaction import get_interaction
import traceback
from tools.document_tool import retrieve_data
async def get_assistance_gemini(user_preference:str,session:AsyncSession):
    result=await get_interaction(user_preference=user_preference,model="gemini-3.5-flash-lite",fallback_model="gemini-3.1-flash-lite")
    if result is None:
        yield "AI service is currently unavailable. Please try again later."
        return
    interaction,used_model=result
                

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
        arguments=json.loads(arguments)
        if tool_call.name == "retrieve_data":
            print("retrieve data tool used")
            try:
                result= await retrieve_data(query=arguments["query"],session=session)
                formatted_result="\n\n".join(result)
                print(formatted_result)
            except Exception:
                yield "Sorry, I couldn't retrieve information from the library right now."
                
                traceback.print_exc()
                raise

        input = [{
            "type": "function_result",
            "name": tool_call.name,
            "call_id": tool_call.id,
            "result": [
                {
                    "type": "text",
                    "text": formatted_result
                }
            ]
        }]
        tool_result=await get_interaction(model="gemini-3.5-flash-lite",user_preference=input,fallback_model="gemini-3.1-flash-lite",previous_interaction_id=interaction_id)
        if tool_result is None:
            yield "AI service is currently unavailable. Please try again later."
            return
        interaction,used_model=tool_result
        second_input_tokens=None
        second_output_tokens=None
        async for event in interaction:
            if event.event_type == "step.delta" and event.delta.type == "text":
                yield(event.delta.text)
            elif event.event_type=="error":
                yield "there was an error during the stream"
                return