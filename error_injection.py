import os
from llm import llm_with_reasoning
# LLM will be used to generate different types of errors in the code. The errors will be injected into the code to test the robustness of the system. The types of errors that can be injected include syntax errors, logical errors, and runtime errors. The LLM will generate these errors based on the context of the code and the specific requirements of the testing process.


# First Error Type: Hallucination Errors

def inject_error_in_llm_output(agent: str, answer: str) -> str:
    """
    Injects a {error} into the provided code.
    A {error} is when the model generates information that is not present in the input or context.Don't add "Here is the modified text with a {error} error injected"
    """

    if os.getenv("ERROR_INJECTION_ENABLED") != "True":
        return answer
    
    if os.getenv("ERROR_ENJECTION_AGENT") != agent:
        return answer
    
    
    error = os.getenv("ERROR_ENJECTION_VALUE", "Use Student score = 62")


    query = f"Transform this answer using this: {error} into the following answer term:\n{answer}"
    output = llm_with_reasoning(query,'meta-llama/llama-3.3-70b-instruct',1).content

    

    return  output

