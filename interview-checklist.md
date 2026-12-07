# Your interview checklist

Eight questions an interviewer is likely to ask about a project like this. At the end of each module, fill in the rows that module covers, **from your own build**: the file that does it, what you saw in a done check, and one number from the steps under a reply or from LangSmith. By the end of Module 6, this page is your script.

Page 01 copies this file into your `FinnacleDesk` project; fill it in there. Git saves it with your work, and the starters never overwrite it.

Some answers come from what **you** built, and some from the full FinnacleDesk your facilitator shows. Say which is which: "I built the claims tool; the full version adds an allow-list of tools" is a strong, honest answer.

| # | The question | Modules that give you the answer | What to point to |
|---|---|---|---|
| 1 | Walk me through your architecture. Why this many parts? | 1, 3a, 3b, 6 | The chat page, the server, `handle()`, the agent and its tools; what you would not add, and why |
| 2 | How do you know the AI's answer is right? | 2, 6 | The rule ID quoted from the search; the code that removes a made-up rule ID; your evals |
| 3 | What is the agent not allowed to do, and how is that enforced? | 3a, 3b, 4, 5 | The claims tool with no employee-ID input; the refusal before any AI call; the 4-call limit; the code deciding the claim; the manager's approval |
| 4 | What happens when the model's API fails or limits you? | 1 | Three tries with a growing wait, then an apology; the Wi-Fi done check |
| 5 | What data goes to the model, and should it? | 1, 3a | Made-up data only; keys in `.env`; the asker never taken from the message |
| 6 | Which data structure or algorithm does your system rely on, and why? | 2, 3b, 4, 5 | See the table below |
| 7 | What does one answer cost, and how slow is it? | 1 to 4, 6 | The tokens and seconds under a reply; the cost in LangSmith; why Module 3b needs two or three AI calls; the cost and latency lines in your eval report |
| 8 | What did you build, and how did you work? | All | Your Git tags; the piece you built in each module and what was given; Kiro's notes in `guide-history`; one Kiro recommendation you rejected, and why |

## The data structures and algorithms in your build (question 6)

| Module | Where | What it is | Why it matters |
|---|---|---|---|
| 1 | The retries | A wait that doubles each time (exponential backoff) | Gives a busy service room to recover |
| 2 | The handbook search | Vectors compared by similarity; the best k kept (top-k) | Finds meaning, not matching words |
| 2 | The rule-ID check | A set of the IDs the search returned | Membership is checked in one step, however many rules there are |
| 3b | The agent | A graph: a model step, a tool step, and an edge that checks the limits | The path is fixed and testable; it can't loop forever |
| 3b | The guard | A pattern match on staff IDs, before any AI call | No wording can reach the model with someone else's ID |
| 4 | The rule card | A decision table, read from a file | A limit changes without a code change |
| 4 | The duplicate check | A set of (vendor, date) pairs from the employee's earlier claims | Each duplicate check is one lookup, however many claims there are |
| 5 | The claim's life | A state machine: waiting, then approved or rejected | No claim can skip a step or go back |
| 5 | Exactly once | One conditional update, with a signature (a hash) on the link | The first click wins; a changed link is refused |

## Your notes

For each question, write two or three sentences in your own words, with one real number or file name from your build.

1. The web server recieves the questions from the user. then it passes that question to the handler, which searches the handbook for relevant rules. then it calls the ai model to generate the answer and replies to the user. 
The mcp is a protocol that connects the ai model to different tools used by it. when the handler needs to call a tool, it starts the mcp server, which sends the tool call with id of who's calling the tool and then returns the result.
guard is added like a firewall which runs before ai interaction to stop malicious prompts. using regex pattern matching to refuse sending malicious prompts saves api calls and tokens.

2. We know that AI's answer is right because when someone asks any question, the handler first searches the handbook and tells gemini only to answer based on handbook passages provided and cite the rule id.
each eval case runs a complete interactin and checks if ai cite the right rule and does it give the right decison and does it refuse correctly.

3. Ai model cannot specifiy which employee's claim to retrieve. when ai model calls the tool, it doesn't pass any employee id. the 
employee id is set by the system, so even if the model asks for someone else's data the tool cant accept that parameter.
the gaurd prevents the agent from accessing another employee's claim. THe agent cannot call the AI more than 4 times since the routing edge checks ai calls. the agent cannt decide the claim outcome.
The agent cannot decide if the claim is approved, refused or sent to the manager. AI  only reads the reciepts and extracts vendor, date and category from the image.
The agent cannot approve or reject claims on its own, it only sets status = manager_review and only manager can reject or approve. AI cannot create approve or reject links or change any links or change any decision after its made

4. first the model is called, if the first try fails, it waits for 1 second. if the second try fails, it waits for 2 seconds. if the third try fails, it shows the error.

5. we are using synthetic data here, so only synthetic data goes in the model. all the api keys are stored in .env files, so those keys are never sent to the model. the model never knows who is asking. the model can decide what tools to call, but system decides whose data to return, not the model.

6. we use exponential backoff to handle failures of gemini api. vector search with top k is used to send 5 relevant rules which are similar based on cosine similarity of the questions.
RegEx is used as a pattern matching algorithm. LangGraph is used for explicit routing and preventing infinite loops.
Set of tuples is used to detect duplicates in module 4.
HMAC-SHA256 is used to create signatures for approval links. Regular espressions is used to validate each part before checking the signature. Timing safe string comparision is usedinstead of ==

7. total cost of an answer is sum of cost of input tokens and outpput tokesns. 
in module 4 there are no ai calls so it is not costing anything since no tokens are used.

8. We started by integrating the Gemini API, where I implemented API calls, retry mechanisms and token and latency tracking.
I worked on RAG (Retrieval-Augmented Generation), where I indexed finance handbook PDFs, stored their embeddings in ChromaDB and used semantic search to retrieve relevant policy information before generating answers. 
In the next modules, I implemented MCP tools to allow the AI to retrieve an employee's expense claims while ensuring that employees could only access their own data. I also developed an agent loop that allows Gemini to decide when a tool needs to be called and use its results to answer questions. 
For expense processing, I implemented deterministic business logic in Python to check meal limits, submission deadlines and duplicate claims, rather than relying on the AI to make financial decisions. I then worked on the manager approval flow, where I implemented secure, one-time approval and rejection links using HMAC tokens, along with token expiry and duplicate-action handling. 
I worked on the evaluation module, where I created test scenarios to check answer correctness, citation accuracy, hallucinations, refusal behaviour and handling of malicious inputs. 
I integrated LangSmith for tracking token usage, cost and latency, and GitHub Actions to automatically run evaluations whenever code is pushed. We followed a structured G.U.I.D.E. development workflow throughout the project, where each module involved understanding requirements, planning, implementation, testing and maintaining an audit trail. We maintained separate Git tags for each completed module to track the development process.


