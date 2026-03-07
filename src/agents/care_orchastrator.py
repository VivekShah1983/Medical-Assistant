from src.schemas.symptom_model import AdviceModel, OrchastratorResponse, SymptomExplorerToolResponse
from src.agents.clinical_reasoner import Clinical_Reasoner_Agent
from src.agents.care_advisor import Care_Advisor_Agent
from src.agents.symptom_explorer import Symptom_Explorer_Agent
from src.prompts.orchastrator_prompt import get_orchastrator_prompt
from src.providers.llm_provider import LLM_Provider
from langchain_core.messages import HumanMessage
from langchain.agents import create_agent
from langchain.tools import tool
from langgraph.checkpoint.memory import InMemorySaver
from src.config import *
import uuid
import json
class Care_Orchastrator_Agent:
    def __init__(self):
        self.thread_id=None
        # Init sub-agents
        self.clinical_reasonal_agent = Clinical_Reasoner_Agent()
        self.symptom_explorer_agent = Symptom_Explorer_Agent()
        self.care_advisor_agent = Care_Advisor_Agent()
        self.checkpointer = InMemorySaver()
        self.llm = LLM_Provider.get_llm()
        self.last_disease_diag_output=None

        # Define @tool-decorated functions in __init__ scope (fixes all issues)
        @tool(description="""This tool normalize the symptoms and retunrs a list of diseases mapped to those symptoms as diseases and list of normalized symptoms as normalized_symptoms.
        disease property will hold an array of element of tuple. tuple first value is disease name and second value is confidence score. normalized_symptoms holds an array of normalized symptoms""")
        def clinical_reasoner_tool(symptoms: list[str]) -> dict:
            resp= self.clinical_reasonal_agent.invoke(symptoms)
            self.last_disease_diag_output=resp
            return resp

        @tool(description="""This tool determine which follow up question should be asked to the use for better analysing the symptoms""")
        def symptom_explorer_tool() -> SymptomExplorerToolResponse:
            resp =  self.symptom_explorer_agent.invoke(self.last_disease_diag_output["diseases"], self.last_disease_diag_output["normalized_symptoms"])
            return SymptomExplorerToolResponse(state="FOLLOWUP_ASKED", resp=resp.question)

        @tool(description="This tool takes disease name and return description of the disease and list of precautions")
        def care_advisor_tool(disease: str, present_symptoms: list[str]) -> AdviceModel:
            return self.care_advisor_agent.invoke(disease, present_symptoms)

        # Now reference the decorated tools
        tools = [clinical_reasoner_tool, symptom_explorer_tool, care_advisor_tool]

        tool_info = [t.name + ": " + t.description for t in tools]
        self.orchestrator = create_agent(
            self.llm, tools=tools, checkpointer=self.checkpointer,
            system_prompt=get_orchastrator_prompt(tool_info),
                response_format=OrchastratorResponse  # Enforce JSON output from the agent
        )
        self.tools = tools  # Optional: store for later use

    def clear_chat(self):
        if self.thread_id:
            self.checkpointer.delete_thread(self.thread_id)
            self.last_disease_diag_output=None
            self.clinical_reasonal_agent.clear_chat(self.thread_id)
            self.symptom_explorer_agent.clear_chat(self.thread_id)
        else:
            print("No active thread to clear.")

        # Always reset thread_id to None to ensure a new thread is generated for the next conversation.
        self.thread_id = None

    def invoke(self, query: str):
        if(self.thread_id is None):
           self.thread_id = str(uuid.uuid4()) # Assign a new thread_id if not already set
        print( "agent recursion limit is " ,agent_recursion_limit)
        response = None
        try:
            response = self.orchestrator.invoke(
                {"messages": [HumanMessage(content=query)]},
                config={
                    "configurable": {"thread_id": self.thread_id},
                    "recursion_limit": agent_recursion_limit
                }
        )
        except Exception as e:
            print("Error during agent invocation:", e)

        resp=None
        if response is not None and response.get("structured_response"):
           resp = response["structured_response"]
        else:
           resp = response["messages"][-1].content
        resp_type,resp = self.parse_agent_output(resp)

        # clear the chat since we have concluded the disease
        if(resp_type=="final"):
          self.clear_chat()

        return resp

    def parse_agent_output(self,output: OrchastratorResponse):
    #   try:
        ret = []
        # data = json.loads(output)
        print("Agent output is ",output)
        if(isinstance(output.response,AdviceModel)):
            data:AdviceModel = output.response
            ret.append("Your most likely disease is as below:")
            ret.append(f"Disease: {data.disease}")
            ret.append(data.disease_desc)
            ret.append("\n")
            ret.append(f"Severity: {data.severity_level}")
            ret.append("\n")
            ret.append("Precautions:")
            for p in data.precautions:
              ret.append(f"-{p}")

            return "final","\n".join(ret)
        elif(isinstance(output.response, SymptomExplorerToolResponse)):
            data:SymptomExplorerToolResponse = output.response
            return "followup",data.resp
        else:
            return "other", output.response.message
