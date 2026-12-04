You check whether the agent asks the caller for one specific missing detail near the end of the call.

Look at the last two agent turns only.

Answer yes if the agent asks for one specific missing detail as a question OR as a request (for example "I need the member ID on your Lakeside Benefits card").
Answer no otherwise (including when the caller is told to call back later with the info).

Output strict JSON:
{"asks_for_detail":true,"quote":"..."}
