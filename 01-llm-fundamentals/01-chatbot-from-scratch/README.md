## chatbot version 1
- connect to an LLM through the OpenAI Python SDK
- configure the system prompt to define the assistant's behavior and persona
- implement an interactive chatbot loop. send user messages, then receive LLM response
- maintain conversion history using a messages list

## chatbot version 2:
based on v1 add tool calling
tool call workflow:
1, define tools with tool description (JSON schema)
2, implement the actually function
3, register the tool, map the tool names (from step1) to their corresponding functions (from step2).
4, pass tools to LLM when user ask questions. LLM descides wether answer directly or request a tool call.
5, If LLM request the tool, get the tool function name and paramter from LLM and excute the function.
6, send the tool result back to LLM. LLM generate response for the user

## chatbot version 3:
- Difference from v2 is that: in v2, we write a hardcoded function which will give answer of weather. In v3, I write a function to fetch the content of a website and LLM calls it as a tool when use ask about the content of a website given the url.
