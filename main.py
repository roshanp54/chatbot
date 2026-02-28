# from langchain_openai import ChatOpenAI
# from langchain_anthropic import ChatAnthropic

from pydantic import BaseModel
from langchain_core.output_parsers import PydanticOutputParser
from langchain_core.prompts import ChatPromptTemplate #for setting promt template
from langchain.agents import create_tool_calling_agent,AgentExecutor #for creating agent and executing agent




import os
from dotenv import load_dotenv
from langchain_groq import ChatGroq

#tools importing
from tools import search_tool,wiki_tool,save_tool

load_dotenv()


#setting promt template
# ->defining a special simple class which will specify the type of content structure that we want our LLM to generate and take input as

class ResearchResponse(BaseModel):
    topic:str
    summary:str
    sources:list[str]
    tools_used:list[str]
#here above specify all of the fields that you want as output from your LLM call, you can make it as complcated as you want but remeber
# you have to inhert form base model 

#creating an object of ai.
llm = ChatGroq(
    model="llama-3.1-8b-instant",
    api_key=os.getenv("GROQ_API_KEY")
)

#parser used for input promt structure and ai response structure
parser =PydanticOutputParser(pydantic_object=ResearchResponse) #this is base model uses for output struture
#this parser will allow us to take the output of LLM and parse it into ResearchRespone Class and we can use this(parser) as normal python obj


#PROMPT TEMPLATES->
prompt = ChatPromptTemplate.from_messages(
    [
        (
            "system",
            """
You are a research assistant.

Return output STRICTLY in this format:
{format_instructions}

IMPORTANT:
- sources MUST be JSON list
- tools_used MUST be JSON list
- No extra explanation outside JSON.
"""
        ),
        ("placeholder", "{chat_history}"),
        ("human", "{query}"),
        ("placeholder", "{agent_scratchpad}")
    ]
).partial(format_instructions=parser.get_format_instructions())#this is where base model uses for input struture


#CREATING SIMPLE AGENT
tools=[search_tool,wiki_tool,save_tool]
agent= create_tool_calling_agent(
    llm=llm,
    prompt=prompt,
    tools=tools,
)

max_iterations=5 ## agent got invoke multiple times, The agent keeps invoking tools until it thinks it has enough information to answer
    ## OR until it hits a limit (iterations / timeout). not using rn may be later or you can do Verbose=False so no internal seraching will
    ##show only the final output will show, if it hit max iteration give the best output what he got till no w
## also save money as it increrase api call and every call = money increse

agent_executor=AgentExecutor(agent=agent,tools=tools,max_iterations=max_iterations,verbose=True)
user_query=input("Enter your Query:")
raw_response=agent_executor.invoke({"query":user_query})

#OUTPUT PARSING

#creating structured response from raw response that ai gives you back

#----------------------------------------------------------------------------------------
# structured_response=parser.parse(raw_response) we cant use this cuz
# What parser actually expects
# {
#   "topic": "Capital of Nepal",
#   "summary": "The capital of Nepal is Kathmandu.",
#   "sources": ["Wikipedia"],
#   "tools_used": ["search"]
# }
# due to the base model class ,but  When you run:

# raw_response = agent_executor.invoke(...)

# LangChain returns a dictionary wrapper, not just LLM text.

#------------------------------------------------------------------------------------------

try:#sometime ai can messup the output struture
    structured_response=parser.parse(raw_response.get('output'))
    print(structured_response)
except Exception as e:
    print("Error parsing response",e,"Raw Respone- ", raw_response)


#---------------------------------------------------------------------------------------------
# print(structured_response.topic)
#  # NOw we can also do this as now Because structured_response is now a Pydantic object, not a string or dict. 
##this gives any advantage when accesing vlaues rather than just having plane text
# After parsing:
# parser.parse() → ResearchResponse object

# So:
# structured_response = parser.parse(raw_response["output"])##(this is an object)
##so structred_response=object

# creates an object like:

# ResearchResponse(
#     topic="Nepal",
#     summary="Kathmandu is capital",
#     sources=["Wikipedia"],
#     tools_used=["search"]
# )


#---------------------------------------------------------------------------------------------------
# in basemodel inherted class Research ResearchResponse
# same we did for topic, summary and since topic is an atatribute of that class so obj can access usign dot
# When you write:

# class Person:
#     name: str

# ✅ What it actually means

# ➡️ You’re declaring that this class is expected to have an attribute name of type string (str).
# ➡️ But no value is assigned yet — it doesn’t point to anything.
# #--------------------------------------------------------------------------------------------------