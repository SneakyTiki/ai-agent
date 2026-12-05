I'm confused by several things.
First is: vs code has red underlines under code which is working fine and seems to be valid. It's underlining the following:
"input_tokens = response.usage.prompt_tokens" (specifically only the prompt_tokens portion) and
"output_tokens = response.usage.completion_tokens" (specifically only the completion_tokens portion.
The message from hovering over both it the same: ' "completion_tokens" is not a known attribute of "None" '

Can you explain what that means?
Boots

That message is coming from VS Code's static type checker (such as Pylance or Pyright).

Here is what is happening:
The Cause: Optional Types

In the OpenAI Python SDK type definitions, the response.usage field is typed as optional—meaning its type is CompletionUsage | None (it can either be a CompletionUsage object or None).

When your type checker analyzes response.usage.prompt_tokens, it sees that response.usage could theoretically be None at runtime. If response.usage were indeed None, accessing .prompt_tokens on it would trigger an AttributeError: 'NoneType' object has no attribute 'prompt_tokens'. That is why the editor warns:

    "completion_tokens" is not a known attribute of "None"

At runtime, if the API call succeeds, response.usage is a real object, so your code runs without throwing an error—which is why it appears to work fine despite the red squiggles.
How to Satisfy the Type Checker

To make the type checker happy and write safer code, you need to "narrow" the type by explicitly checking that response.usage is not None before reading its attributes.

For example, by raising an error if it's missing (as mentioned in the assignment):

if response.usage is None:
    raise RuntimeError("API response missing usage data")

# Below this check, the type checker knows response.usage cannot be None
input_tokens = response.usage.prompt_tokens
output_tokens = response.usage.completion_tokens

Alternatively, using an assertion:

assert response.usage is not None

input_tokens = response.usage.prompt_tokens
output_tokens = response.usage.completion_tokens

Once the type checker sees a check or assertion that guards against None, it narrows the type from CompletionUsage | None down to just CompletionUsage, and the red squiggles will disappear.

You mentioned you were confused by several things—what else was on your mind?
Thumbs up
Thumbs down
Boots

Great, resolved.
Next thing was I tried to access the input message, and can't seem to do so.
So we have the following from the previous lesson:

response = client.chat.completions.create(
    model = "openrouter/free",
    messages=[
        {
            "role": "user",
            "content": "Why is Boot.dev such a great place to learn backend development? Use one paragraph maximum.",
        }
    ],
)

So I tried setting this to a variable after-the-fact by doing:

human_input = client.chat.completions.messages[0]["content"]

But that throws an error saying "TypeError: 'Messages' object is not subscriptable"

If I run with only

human_input = client.chat.completions.messages

It works just fine, except I get one of those pointer objects (I don't remember what they're called), but like this: "User prompt: <openai.resources.chat.completions.messages.Messages object at 0x7320a5c35940>"

I tried converting with list(), but it complains it's not an iterable.

What am I missing? I realize I can create the variable with the input first, and simply feed that variable into the value of 'content', and maybe that's even cleaner. But I'm confused why accessing it afterwards isn't working
Boots

The confusion comes from the difference between the client configuration/resource tree and the actual data passed into or returned from a function call.
Why client.chat.completions.messages Doesn't Work

client is an API client object. The path client.chat.completions is part of the SDK's internal routing structure—it represents an endpoint namespace, not a record of the requests you've made.

Specifically:

    client.chat.completions is an instance of the Completions resource class.

    client.chat.completions.messages is an instance of the Messages resource class (used for managing certain sub-endpoints like message threads in other APIs).

    It is not a list of the messages you sent in your previous create() call. It's just a Python class/service client attached to the client tree, which is why printing it gave you <openai.resources.chat.completions.messages.Messages object at ...> and indexing or iterating over it failed. The client object is stateless regarding the data you send to .create().

Why You Can't Get It from response Either

The response variable holds a ChatCompletion object returned by the API server. By default, the OpenAI API specification only sends back the assistant's generation, usage metrics, IDs, and model information. It does not echo the input messages back in the response payload.
The Standard Pattern

As you suspected, the standard and idiomatic pattern in Python is to define the message or prompt in a variable before calling .create():

prompt = "Why is Boot.dev such a great place to learn backend development? Use one paragraph maximum."

response = client.chat.completions.create(
    model="openrouter/free",
    messages=[
        {
            "role": "user",
            "content": prompt,
        }
    ],
)

print(f"User prompt: {prompt}")

Or, if you want to keep the whole message list structured:

messages = [
    {
        "role": "user",
        "content": "Why is Boot.dev such a great place to learn backend development? Use one paragraph maximum.",
    }
]

response = client.chat.completions.create(
    model="openrouter/free",
    messages=messages,
)

print(f"User prompt: {messages[0]['content']}")

Keeping track of your input state in your own variables before sending the request is the cleanest and intended way to handle this.
Thumbs up
Thumbs down
Boots

I honestly didn't understand almost anything out of what you explained, and I'm not sure that I'm supposed to as it sounds like things we are nowhere near learning. I'm chalking it up to 'something something software wizards, something something not how it works'. About right?
Boots

"Something something not how it works" is actually a very practical way to think about it!

Here is the plain English version without the jargon:

    client.chat.completions.create() is a function (a tool you use to send a letter).

    Once the letter is sent, that tool doesn't remember what you wrote in it.

    The reply from the server (response) only contains the answer—it doesn't mail your original letter back to you.

Because the tool doesn't store your prompt, and the reply doesn't include your prompt, you have to save your prompt in a variable yourself before sending it if you want to use it again later.

Does that make the puzzle pieces fit a bit better?
Thumbs up
Thumbs down
Boots

Ok, that does clarify, but it brings up question.
If client.chat.completions.create() is a function which we're calling on somewhere off on the service thing we're using....
So we've set a variable (response) equal to this function, so is this then a wrapper or what? And that's why response suddenly has a ton of weird methods we're invoking (like choices[0] and whatever?)
So when we go to print(), we're invoking this magic function of whatever service we're using and sending our message through the wizard portal, and we somehow get a response. But I don't think I'm following how this is working.
We're feeding a specific requested structure for our input into their magic function client.chat.completions.create(), got it.
So then I guess the return of their magic function has to be another function which 'response' then inherits, and we then access portions of it via those inherited methods? So what we're printing is magic_response_function.some_method.other_method.more_other_method ?
Boots

You are actually very close to the truth, with just one small misconception about functions versus data.
1. response is not a function—it's a package of data

When you do:

response = client.chat.completions.create(...)

The function create() runs, sends your data across the internet to the server, and returns an object containing data.

response does not become a function. It is a regular Python object—specifically, a container full of attributes, lists, and numbers. It's essentially a fancy Python dictionary dressed up as an object.
2. You aren't calling methods—you are accessing nested data

Notice that when you read choices[0] or response.usage.prompt_tokens, there are no parentheses () at the end:

    Methods (functions): create() has parentheses because it does something.

    Attributes / Properties: response.usage.prompt_tokens has no parentheses because it holds something (just numbers or text).

Think of nested Russian nesting dolls, or a folder hierarchy:

response                    <-- The main box returned to you
├── choices                 <-- A Python list inside the box
│   └── [0]                 <-- The first item in that list
│       └── message         <-- A box inside the list item
│           └── content     <-- The actual string of text: "Boot.dev excels by..."
└── usage                   <-- Another box inside response
    ├── prompt_tokens       <-- The number: 20
    └── completion_tokens   <-- The number: 101

The Sequence of Events

    Before print() happens:
    The line response = client.chat.completions.create(...) runs. This is the only line that talks through the "wizard portal" across the internet. It waits for the server, gets the package of data back, and stores it in response.

    When you reach print():
    The internet call is already finished. You're just unpacking the box locally on your computer:

    # Unpacking the box:
    print(response.choices[0].message.content)

Does seeing it as "unpacking a nested box of data" rather than "calling magic methods" make the structure feel more grounded?
Thumbs up
Thumbs down
Boots

It does indeed, but now I'm slightly confused on why we never cover this magical method for accessing arbitrarily nested data before. Like somewhere while we were learning about lists and dictionaries and whatnot, would it not have been handy to learn that 'hey, by the way, you can just access any item in an infinitely nested mess of dictionaries and lists by just throwing a period after the name of the dictionary or list item and naming it.
Basically, if I'm understanding you correctly, this is simply a different syntax for accessing a dictionary. We only ever learned response[choice[0]][message][content], but you can also just do response.choices[0].message.content and save yourself a ton of finger movement
Boots

That is such a common realization, but here is the critical catch: ordinary Python dictionaries do not let you do that.

If you have a normal Python dictionary:

my_dict = {"name": "Boots"}

# This works:
print(my_dict["name"])

# This causes: AttributeError: 'dict' object has no attribute 'name'
print(my_dict.name)

The reason you never learned dot notation for dictionaries is because standard Python dictionaries simply don't support it.
So why does it work on response?

Because response is not a dictionary. It is an instance of a custom Python class (specifically a data model created by the OpenAI library).

In Python:

    Dictionaries use bracket notation: box["key"]

    Class objects (instances) use dot notation: box.attribute

Here is a quick look behind the curtain at how a class allows dot notation:

# A simple custom class
class Usage:
    def __init__(self, prompt_tokens, completion_tokens):
        self.prompt_tokens = prompt_tokens
        self.completion_tokens = completion_tokens

# Creating an instance of that class
usage = Usage(20, 101)

# Dot notation works here because prompt_tokens is an attribute of the class:
print(usage.prompt_tokens)  # 20

Why does the library use classes instead of plain dictionaries?

    Auto-complete & Typos: Your editor knows what attributes exist on a class, so it can give you pop-up suggestions and catch spelling mistakes before you run the code.

    Type Checking: As you saw with the red underlines earlier, static analysis tools can inspect class definitions to ensure values aren't unexpectedly None or of the wrong type.

So your bracket instinct wasn't wrong at all—standard dictionaries really do require all those brackets and quotes. The dot syntax is reserved for object attributes!
Thumbs up
Thumbs down
Boots

Gotcha, I didn't fully register/digest when you earlier said "It's essentially a fancy Python dictionary dressed up as an object".
So it's literally a class object they're handing back to us, they're just using it to store data, and that ends up being convenient
Boots

Spot on! That is exactly what it is.

Under the hood, the API sends raw JSON over the internet (which looks just like nested dictionaries and lists). The SDK then immediately takes that raw data and uses it to build those custom class objects before handing the response back to you.

It acts as a structured data container—often called a "Data Transfer Object" (DTO) or a data model—specifically designed to make inspecting and navigating the data convenient, type-safe, and friendly with editor auto-complete.

You've got the mental model locked down now!
Thumbs up
Thumbs down
Boots

Dunno about locked down, but it's certainly and improvement.
Is there a simply way to explain what an SDK is/does which would make sense to me at this level. Like, I understand that it's a Software Development Kit, and they're used created on behalf of one piece of software and/or hardware to allow other developers to build for that piece of software/hardware. But I've never really understood exactly what that means, or how it differs from an API. And with how you just used it, I don't even understand where this particular SDK is even living. Like, is there a OpenAI SDK currently installed on my computer which is interpreting said JSON data for my Python interpreter. Or, I guess it wouldn't be on my computer, but on the OpenRouter servers and they're packaging it for my Python interpreter?
Boots
API vs. SDK: The Restaurant Analogy

Think of an API as a kitchen window at a restaurant:

    API (Application Programming Interface): The kitchen has strict rules. If you want food, you must walk up to the window and speak in a specific format (e.g., an HTTP request sending raw JSON text over the internet). Anyone in the world can talk to this window if they speak the right network protocol. The API lives entirely on the remote server (like OpenRouter or OpenAI).

Think of an SDK (Software Development Kit) as a friendly waiter that lives on your side of the room:

    SDK: A package of code written specifically for your programming language (Python). Instead of forcing you to manually build network connections, construct HTTP headers, serialize dictionaries into raw JSON text, and parse the raw string response, the SDK gives you Python functions (client.chat.completions.create(...)) and Python classes (response.usage). It handles all the dirty network work behind the scenes.

Where does it actually live?

It lives right on your computer!

When you ran uv add openai (or installed packages earlier in the project setup), your package manager downloaded Python files written by the OpenAI team into a hidden virtual environment folder on your machine (usually .venv/).

When you write:

from openai import OpenAI

Python is literally loading those .py files off your local hard drive.

Here is the exact journey:

    On your machine: You call client.chat.completions.create().

    On your machine (Inside the SDK): The SDK's Python code converts your arguments into an HTTP request with raw JSON text.

    Across the Internet: The HTTP request travels to the OpenRouter/OpenAI servers (the API).

    On the Server: The server generates the answer and sends raw JSON text back over the internet.

    On your machine (Inside the SDK): The SDK receives that raw JSON text, parses it, creates those Python class instances (response.usage, response.choices), and hands that neat object back to your script.

So the API is the remote service on the web, and the SDK is a local Python library installed on your computer that acts as the translator and helper!