I'm unclear what should be happening in my code when there are tool calls. As described, it sounds like when there are tool calls, we don't get a model response, simply a list of the tool calls attempted by the model. Am I missing something?
Boots

You aren't missing anything—that is essentially how tool calling works in practice.

When the model decides it needs to call one or more tools, its primary output for that turn is the list in message.tool_calls. In most cases, message.content will be empty or None because the model has deferred answering until it sees the output of those tools.

Here is the flow of what actually happens:

    User asks a question:
    "what files are in the pkg directory?"

    Model inspects available tools and responds with a tool call:
    Instead of generating final text in content, it populates message.tool_calls with the function name (get_files_info) and arguments ({"directory": "pkg"}).

    Your application executes the function:
    Your Python code runs the actual get_files_info function locally using those arguments to get the result (e.g., ["calculator.py", "morelorem.txt", "render.py"]).

    You send the results back to the model:
    In subsequent steps (which you'll build in upcoming lessons), you append the model's tool call message and a new message with role "tool" containing the function's output to messages.

    Model generates the final response:
    Now that the model has the tool results in its context history, it generates normal conversational text in message.content (e.g., "The files in pkg are calculator.py, morelorem.txt, and render.py.").

So for this specific lesson, checking whether message.tool_calls exists and printing the requested calls (or falling back to printing message.content if there are no tool calls) is all that's expected.
Thumbs up
Thumbs down
Boots

So even though when I checked it, it seemed to work fine, and passed correctly the second time I submitted, when I originally submitted, the model failed and tried to tool call against root on the pkg request. How common would you say this is?

STEP 2 · Check the model requests a file listing for pkg
Command: uv run main.py "what files are in the pkg directory?"
Safe step

Checks:

PASS · 1. Exit code
  Expected: 0
  Actual:   0

FAIL · 2. Expect stdout to contain all of:
      - ''directory': 'pkg''
      - 'get_files_info'
  Error: expected stdout to contain 'directory': 'pkg'

Standard output
Calling function: get_files_info({'directory': '.'})
Bot response:
I'll check the current directory to find the pkg directory.

🛡︎ This was a safe step.
You haven't passed, but you also haven't lost armor or Sharpshooter progress.
Boots

Hold on tight — conjuring the solution!
...Behold! The runes align — the solution is revealed.

This is fairly common, especially with smaller or free-tier models (like the openrouter/free endpoint).

There are two main reasons this happens:
1. Model Non-Determinism & Temperature

LLMs are probabilistic by nature. Even with the exact same prompt, there is a probability distribution over the tokens the model selects. Unless the sampling temperature is set to 0.0, the model can choose different valid-looking reasoning paths on different runs.
2. "Exploratory" Reasoning

Notice the message output alongside the tool call:

I'll check the current directory to find the `pkg` directory.

The model reasoned: "I don't know yet whether pkg actually exists here or where it is, so I should look around the root first." While logical from an agent's perspective, it guessed wrong about what was expected in a single-turn scenario.
How this is handled in production

In real-world agent development, you run into this frequently. Teams mitigate it in a few ways:

    Tighter tool descriptions and system prompts: Specifying exact behavior (e.g., "If the user mentions a specific directory name, inspect that directory directly rather than scanning the parent").

    Zero temperature (temperature=0.0): Reduces randomness, making tool selection much more consistent.

    Multi-turn loops: In a complete agent, this failure isn't fatal—the model would inspect ., see pkg/, and immediately issue a second call for pkg/ before answering the user.

    Model capability: Larger models (like Claude 3.5 Sonnet or GPT-4o) follow parameter schemas and prompt nuances significantly more reliably than smaller open-source models.

Notice that Boot.dev marked that step as a Safe step (noPenaltyOnFail: true). The course creators explicitly anticipate this non-deterministic behavior from the free endpoint, ensuring a random model hiccup doesn't penalize your streak or progress.
Thumbs up
Thumbs down
Boots

How can I get the linter to stop complaining about the tool_call.function calls here? (it underlines function)

for tool_call in message.tool_calls:
function_args = json.loads(tool_call.function.arguments or "{}")
print(f"Calling function: {tool_call.function.name}({function_args})")

Says function is unknown to Pylance
Error: Cannot access attribute "function" for class "ChatCompletionMessageCustomToolCall"
  Attribute "function" is unknown
Boots

This happens because the OpenAI SDK types tool_call as a union:

    ChatCompletionMessageFunctionToolCall (a standard function tool call, which does have .function)

    ChatCompletionMessageCustomToolCall (custom or non-function tool calls, which do not have .function)

Because Pylance analyzes all possible types in that union, it warns you that .function might not exist if tool_call happens to be a custom tool call.

Here are the standard ways to handle this in Python depending on how clean or strict you want your code to be:
Option 1: Check tool_call.type == "function" (Most Idiomatic)

Checking the .type attribute lets Pylance narrow down the type automatically:

for tool_call in message.tool_calls:
    if tool_call.type == "function":
        function_args = json.loads(tool_call.function.arguments or "{}")
        print(f"Calling function: {tool_call.function.name}({function_args})")

Inside the if block, Pylance narrows tool_call to ChatCompletionMessageFunctionToolCall, where .function is guaranteed to exist.
Option 2: isinstance Check (Stricter Type Guard)

If you prefer explicit class checking:

from openai.types.chat import ChatCompletionMessageFunctionToolCall

for tool_call in message.tool_calls:
    if isinstance(tool_call, ChatCompletionMessageFunctionToolCall):
        function_args = json.loads(tool_call.function.arguments or "{}")
        print(f"Calling function: {tool_call.function.name}({function_args})")

Option 3: Type Ignore Comment (Quickest)

If you know you're only ever configuring standard function tools and just want Pylance to be quiet:

for tool_call in message.tool_calls:
    function_args = json.loads(tool_call.function.arguments or "{}")  # type: ignore
    print(f"Calling function: {tool_call.function.name}({function_args})")  # type: ignore

Option 1 (if tool_call.type == "function":) is generally the preferred Pythonic solution because it eliminates the warning without needing extra imports or silencing the type checker.
Thumbs up
Thumbs down
Boots

What makes option 2 less preferred over option 1?
Boots

There are two main reasons Option 1 is generally preferred over Option 2:
1. Tagged / Discriminated Unions are the API Design Standard

The OpenAI API response explicitly includes a "type" field on every tool call object (currently "function").

In type theory and Pydantic/TypeScript design, this is called a discriminated union (or tagged union). Pydantic and type checkers like Pylance/mypy are specifically designed to narrow types based on matching these literal tags:

if tool_call.type == "function":
    # Pylance instantly knows this is ChatCompletionMessageFunctionToolCall

It mirrors the underlying JSON structure directly: you are checking the domain field ("type") that the API provided to describe what kind of tool call it is.
2. Fragile Internal Imports

Option 2 requires reaching deep into the SDK's internal type namespace:

from openai.types.chat import ChatCompletionMessageFunctionToolCall

Library authors frequently reorganize or rename internal submodules (like openai.types.chat.*) between minor versions without considering it a breaking change to the main public API.

Option 1 relies only on standard attribute access on objects you already have in memory, requiring no extra imports that might shift around in future package updates.