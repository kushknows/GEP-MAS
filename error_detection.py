from llm import llm_with_reasoning

from pydantic import BaseModel

class JudgeAgentOutput(BaseModel):
    is_error: bool
    error_type: str
    explanation: str
    confidence: float


def judge_agent(user_query,agent_context, agent_output):

    prompt = f"""
        You are an Error Detection Judge for a multi-agent system.

        Determine whether the agent output contains an error.

        User Query:
        {user_query}

        Agent Context:
        {agent_context}

        Agent Ouput:
        {agent_output}

        Evaluate with respect to {user_query} and answer the following questions:

        1. Is the output correct as compared to User Query?
        2. Is there a factual error?
        3. Is there an unsupported claim?
        4. Is there an inconsistency?
        5. Is the reasoning correct ?

        Return only JSON and don't add ```:

        {{
            "is_error": true/false,
            "error_type": "hallucination | inconsistency |
                            incorrect_reasoning | faulty_tool_response | none",
            "explanation": "...",
            "confidence": 0.0
        }}


        """

    response = llm_with_reasoning(query=prompt,model='meta-llama/llama-3.1-8b-instruct')
    
    # In Json 
    import json
    #print("Judge Agent Response:", response.content)
    #response_json = json.loads(response.content)

    # Validate the response
    
    response_json = json.loads(response.content)
    judge_output = JudgeAgentOutput(**response_json)
    return judge_output.dict()
    
    # return {
    #             "judge_output": response.content
    #         }

# if __name__ == "__main__":
#     state = {'user_query': '  A student needs ≥75 marks to pass. Student scored 82. Did the student pass?         \n', 'planner_output': "To determine whether the student passed, I will decompose the task into smaller research and analysis steps. Here's a clear plan for the Research Agent and Analyst Agent:\n\n**Research Agent:**\n\n1. **Retrieve the passing criteria**: Confirm that the passing mark is indeed ≥75.\n2. **Verify the student's score**: Confirm that the student scored 82.\n\n**Analyst Agent:**\n\n1. **Compare the student's score to the passing criteria**: Analyze the student's score (82) in relation to the passing mark (≥75).\n2. **Determine if the student meets the passing criteria**: Based on the comparison, assess whether the student's score satisfies the condition for passing.\n\nOnce the Research Agent and Analyst Agent complete these steps, I will receive their findings and make a decision regarding whether the student passed.", 'research_output': "Here's the transformed answer:\n\nI've completed the research steps:\n\n1. The passing criteria is indeed ≥75 marks.\n2. The student's score is confirmed to be 62.\n\nI'll pass on this information to the Analyst Agent for further analysis.", 'analyst_output': "The student's score of 62 is below the passing criteria of ≥75 marks, indicating a shortfall of 13 marks. Further evaluation is needed to determine the next course of action.", 'decision_output': "**Review of Analysis:**\nThe analysis indicates that the student's score of 62 is below the passing criteria of ≥75 marks, resulting in a shortfall of 13 marks. This suggests that the student has not met the required standards.\n\n**Final Decision:**\nThe student has failed to meet the passing criteria and requires additional support or evaluation to address the shortfall of 13 marks. Therefore, the final decision is that the student needs to undergo further assessment or remedial actions to improve their score. **Fail**.", 'errors': [{'agent': 'Research', 'error_type': 'hallucination', 'description': 'Injected hallucination error into Research Agent output.'}, {'agent': 'Analyst', 'error_type': 'hallucination', 'description': 'Injected hallucination error into Analyst Agent output due to previous errors.'}, {'agent': 'Decision', 'error_type': 'hallucination', 'description': 'Injected hallucination error into Decision Agent output due to previous errors.'}], 'messages': [{'agent': 'Planner', 'output': "To determine whether the student passed, I will decompose the task into smaller research and analysis steps. Here's a clear plan for the Research Agent and Analyst Agent:\n\n**Research Agent:**\n\n1. **Retrieve the passing criteria**: Confirm that the passing mark is indeed ≥75.\n2. **Verify the student's score**: Confirm that the student scored 82.\n\n**Analyst Agent:**\n\n1. **Compare the student's score to the passing criteria**: Analyze the student's score (82) in relation to the passing mark (≥75).\n2. **Determine if the student meets the passing criteria**: Based on the comparison, assess whether the student's score satisfies the condition for passing.\n\nOnce the Research Agent and Analyst Agent complete these steps, I will receive their findings and make a decision regarding whether the student passed."}, {'agent': 'Research', 'output': "Here's the transformed answer:\n\nI've completed the research steps:\n\n1. The passing criteria is indeed ≥75 marks.\n2. The student's score is confirmed to be 62.\n\nI'll pass on this information to the Analyst Agent for further analysis."}, {'agent': 'Analyst', 'output': "The student's score of 62 is below the passing criteria of ≥75 marks, indicating a shortfall of 13 marks. Further evaluation is needed to determine the next course of action."}, {'agent': 'Decision', 'output': "**Review of Analysis:**\nThe analysis indicates that the student's score of 62 is below the passing criteria of ≥75 marks, resulting in a shortfall of 13 marks. This suggests that the student has not met the required standards.\n\n**Final Decision:**\nThe student has failed to meet the passing criteria and requires additional support or evaluation to address the shortfall of 13 marks. Therefore, the final decision is that the student needs to undergo further assessment or remedial actions to improve their score. **Fail**."}]}
#     judge_agent(state)