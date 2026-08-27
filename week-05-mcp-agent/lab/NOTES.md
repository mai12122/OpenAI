1. Which tools are required?
**Ans**: The system provide the tools that answering the university-questions such as:
- search_course: it basically used to look up its course by the code
- get_schedule: used to retrieve the class schedule
- search_policy: used to look up for the policies
- calculate_averrage and calculate_gpa: computer the gpa and average

2. How many tool calls occurred?
**Ans**: Two tool calls occurred:
- search_course was called once for ICT304 and once for FESE307. The total was then calculated from the two returned credit values.

3. Who decided which tools to call?
**Ans** The agent/LLM decided to call search_course for both course codes.

4. Where was the final result produced (which component)?
**Ans** The StudentAssistantAgent produced the final response after receiving the tool results and calculating the total credits.