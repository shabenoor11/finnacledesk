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

1. 
Mod 1: the chat page takes questions as input from the users, server takes request and the backend controls it through the handler acknowledges them. further the app uses certain tools to perform oprations. so overall our app follows a client server approach where every thing works separately to keep it simple.

Mod 3a: we used controlled claims, contains tools which help us solve problems where one employee cannot claim an other employees id or details so they validate claims from users.

Mod 3b: we use workflow using graph. The graph contains a model step, a tool step, an edge that checks the execution limit. this helps the ai to choose a tool and control the path.

Mod 6: the system retrieves information, applies validation, rules and then returns a response

All of these form the architechture and help use build an easy to use model

2.
Mod 2: We used RAG. our system checks the handbook content by vector similarity and then answers the users questions based on the best matching result it can find in the handbook. also give us a satisfactory answer by justifying with proper rules.

Mod  6: we retrieve information from handbook, we validate the references and test the system against expected outputs. We use evals to check that the system produces appropriate answers.

3.
Mod 3a: the agent contains claim tools which are not allowed to take an other employees id

Mod 3b: the id pattern is checked of the staff ids before any ai call and this prevents unauthorised access

Mod 4: the agent is not allowed to reject or approve any of the claims that exceed the limit they are sent for manager approval.

Mod 5: we use a controlled claim approval workflow. We only do once using a conditional update and a signature generated from a hash

4.
Mod 1 : when api model fails our appication takes 3 trials of short intervals time of each increases then it terminates displaying the apology message, we checked this by switching off our wifi

5. 
Mod 1: the app uses fake data of the employee and the .env stores api keys instead of hardcoding it directly in code. 

Mod 3a: the fake data is made and api key is stored in env nd not in the code to provide security and privacy 

6. 
Mod 2: We used vector similarity, the best k kept (top-k) and rule id check 

Mod 3b: We use graph workflow to control the agent's execution and also check patterns of the staff ids

Mod 4: A decision table read from a file and Set of vendor-date pairs

Mod 5: here duplicate checks are done here if there are to many checks needed to be done

7. 
Mod 1,2: the cost and time depends on the no. of tokebns used and how much data processed by them and the latency helps us know the time taken. we use some tools to check the token usage and time req also.

Mod 4: we add a app now line along with the keys in the .eval file to set the date i.e. limit of say 30 days for example.

Mod 6: instead of using tokens and keys for gemini calls we restrict their use by making use of evals where we retrieve data that is already existing and reuse it

8. i built project by refering to modules which had different features and git saved the progress as it was connected with the responses from the terminal
here we made duplicate check and also deadline, compared the receipts that we uploadec and filed them 
We reviewed requirements, checked generated code.
We ran reggression tests in the 6th module
We also used Kiro that is our AI assistant.