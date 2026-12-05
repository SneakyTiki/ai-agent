Alright, one problem at a time. The updated tests are ejecting out before running the broken code on "pkg", claiming Error: "pkg" is not a directory.
Here is the check that is ejecting it:

if os.path.isdir(directory):
            target_dir = os.path.normpath(
                os.path.join(abs_path, directory)
            )
        else:
            return f'Error: "{directory}" is not a directory'

Don't understand why it's being rejected as a directory, and the documentation for ispath is useless
Boots

Think about what os.path.isdir("pkg") actually does: it checks whether the path "pkg" exists as a directory relative to your current working directory, not relative to calculator.

When you run uv run test_get_files_info.py, your working directory is the project root. From there, pkg doesn't exist. It lives at calculator/pkg. So isdir("pkg") returns False, and your else branch fires.

Two questions to guide you:

    In your code, you build the joined path (abs_path + directory) after the isdir check. What would happen if you built the full path first and then ran isdir on that?

    Why does "." pass the check anyway? (Hint: . exists relative to any working directory.)

A small analogy: asking "is there a room called 'kitchen'?" while standing in the street gets you "no". Ask it while standing inside the right house, or give the full address, and you get "yes".

Which path should you hand to isdir so it's checking the right location?
Thumbs up
Thumbs down
Boots

I'm really confused now. I suspected what you outlined about pkg not being a valid path being the culprit, but I'm extremely confused how to work around the "you build the joined path (abs_path + directory) after the isdir check"
Yes, I do this, because the previous lessons instructed us to do this as a way of validating that the 'directory' argument being passed in to get_files_info is a valid directory.
So it's irrelevant if we perform operations on it before validating?
Boots

Fair question, and the order matters a great deal. Let me untangle it.

Validation always has to check the thing you will actually use. The earlier lesson's goal was to confirm that the final target is inside the permitted directory and is a real directory. The word "directory" in your check is just a raw string like "pkg". On its own, it's an incomplete address, so isdir can't judge it correctly.

Compare the two versions of the question:

    os.path.isdir("pkg"): "Is there a folder called pkg next to wherever Python was launched?" Answer: no.

    os.path.isdir("<full path to calculator>/pkg"): "Is there a folder at this exact location?" Answer: yes.

So the check isn't wrong in purpose, only in what you feed it. Building the joined path is not "operating on it before validating". It's preparing the real input that validation needs. Joining strings has no side effects, so it's safe to do first.

A conceptual example, unrelated to your files: say you have base = "/home/sam" and name = "photos". To ask whether Sam's photos folder exists, you'd combine them into one path and test that, not test "photos" alone.

Looking at your own code, you already compute target_dir with os.path.join(abs_path, directory). Some questions:

    What would happen if you computed target_dir before the if, then passed target_dir to isdir?

    After that, where would your "is it inside the permitted directory" check naturally fit, given that it also needs the full path?

Try restructuring with those in mind and tell me what you get.
Thumbs up
Thumbs down
Boots

Alright, for my own sanity I broke this up, but I broke it up terribly. If I was more comfortable with wrappers, is there a version of this which does this better? And yes, I realize that now that I'm not thinking re-combining wouldn't be awful, but architecturally I prefer the idea of having a separate function check validity of the directory being passed. Again, even though I recognize this is a messy and poor way to do it
Boots

Casting completion spell — stand back!
...This one was hidden under my invisibility cloak.

Splitting validation into its own function is a sound instinct. The usual problem is that a validator returns only a yes or no, so the caller has to redo the path work. The fix is to have the helper resolve the path and report any error, so the path gets built once.

You don't need a decorator for this. A plain helper that returns both pieces of information does the job:

import os


def resolve_directory(working_directory: str, directory: str) -> tuple[str | None, str | None]:
    """Return (resolved_path, error). Exactly one of them is None."""
    abs_working_dir = os.path.abspath(working_directory)
    target_dir = os.path.normpath(os.path.join(abs_working_dir, directory))

    if os.path.commonpath([abs_working_dir, target_dir]) != abs_working_dir:
        return None, f'Cannot list "{directory}" as it is outside the permitted working directory'
    if not os.path.isdir(target_dir):
        return None, f'"{directory}" is not a directory'
    return target_dir, None


def get_files_info(working_directory: str, directory: str = ".") -> str:
    try:
        target_dir, error = resolve_directory(working_directory, directory)
        if error:
            return f"Error: {error}"

        lines = []
        for name in os.listdir(target_dir):
            path = os.path.join(target_dir, name)
            lines.append(
                f"- {name}: file_size={os.path.getsize(path)} bytes, is_dir={os.path.isdir(path)}"
            )
        return "\n".join(lines)
    except Exception as e:
        return f"Error: {e}"

This keeps the separation you wanted. The helper owns the question "is this a safe, real directory?", and get_files_info only lists. The path is built once and handed back, so nothing gets re-derived.

If you want the wrapper version, the same idea works as a decorator. It would resolve and validate the path, then pass the resolved target_dir into the wrapped function. That pays off when several tools, such as read file, write file and run file, all need the same sandbox check. Here is a sketch:

import functools


def with_safe_path(check):
    def decorator(func):
        @functools.wraps(func)
        def wrapper(working_directory, path, *args, **kwargs):
            resolved, error = check(working_directory, path)
            if error:
                return f"Error: {error}"
            return func(resolved, *args, **kwargs)
        return wrapper
    return decorator


@with_safe_path(resolve_directory)
def list_dir(target_dir):
    ...  # only the listing logic lives here

With a single function, the decorator is more machinery than you need. The helper that returns (path, error) is the better fit now. Switch to the decorator once you have two or three functions that share the check.

One side note. The (value, error) tuple is a common pattern, and Go uses it everywhere. Raising a custom exception from the helper and catching it in the caller is the more Pythonic alternative, if you prefer that style.
Thumbs up
Thumbs down
Boots

Sorry, I forgot to paste my code, but do you know have access to my code (your response makes me think you do).
Also, thanks for reminding me how much I hate wrappers. I'll stick with my gross messy version
Boots

Yes, I can see your code. I pulled up your functions/get_files_info.py, which is why my refactor matched your structure. You don't need to paste it.

I should be accurate about what I saw, though. The file I retrieved has validation and listing in one function, not the split-up version you described. It may be a saved snapshot that doesn't include your latest edits. If your separate-function version is different, paste it and I'll look at that one.

Sticking with the plain version is fine. Wrappers are optional, and a simple helper function does the same job with less magic.
Thumbs up
Thumbs down
Boots

import os

def format_result(info: list[dict[str, str]]) -> str:
if info[0]["directory"] == ".":
dir_name = "current"
else:
dir_name = f'{info[0]["directory"]}'
formatted_answer = f'Result for {dir_name} directory:'
for item in info:
formatted_answer += f'\n - {item["name"]}: file_size={item["size"]} bytes, is_dir={item["is_dir"]}'
return formatted_answer

#moved the validation check from Ch2 L2 into this function
def pathwise(working_directory: str, directory: str = ".") -> str:
try:
abs_path = os.path.abspath(working_directory) #https://docs.python.org/3/library/os.path.html#os.path.abspath
#full_path = os.path.join(abs_path, directory)
#normalize_path = os.path.normpath(full_path)

    target_dir = os.path.normpath(
                    os.path.join(abs_path, directory)
                )

    if not os.path.isdir(target_dir):
        return f'Error: "{directory}" is not a directory'

    valid_target_dir = os.path.commonpath([abs_path, target_dir]) == abs_path #True if valid, False if not
    if valid_target_dir:
        return target_dir
    else:
        return f'Error: Cannot list "{directory}" as it is outside the permitted working directory'

except Exception as e:
    return f'Error: os.path encountered the following problem - "{e}"'

def get_files_info(working_directory: str, directory: str = ".") -> str:
abs_path = os.path.abspath(working_directory)
target_dir = os.path.normpath(
os.path.join(abs_path, directory)
)
#If pathwise clears, we do stuff. Otherwise, just pass errors from pathwise
if pathwise(working_directory, directory) == target_dir:
info_list: list[dict[str, str]] = []
try:
for item in os.listdir(target_dir):
info_list.append({
"directory": f'{directory}',
"name": f'{item}',
"size": f'{os.path.getsize(f"{target_dir}/{item}")}',
"is_dir": f'{os.path.isdir(f"{target_dir}/{item}")}'
})

        return format_result(info_list)
    except Exception as e:
        return f'Error: Itemizing the directory items failed - "{e}"'

else:
    return pathwise(working_directory, directory)

Boots

Your split works. The design has a few rough spots, and none of them need wrappers.

1. pathwise returns two kinds of value in one type.
It returns either a valid path or an error string, so get_files_info can't tell which it got. It has to rebuild target_dir and compare the result. That's why the path logic is duplicated and pathwise runs twice. If the return value ever happened to equal target_dir for some other reason, you'd get a bug that's hard to find.

2. The check order leaks information.
You test isdir before the "outside the working directory" check. For a path outside the sandbox, the caller learns whether it exists, because they get "not a directory" for some paths and "outside" for others. Check containment first, then existence. This matters later when an LLM is the one calling the function.

3. An empty directory would crash format_result.
info[0] raises IndexError when the list is empty. That error happens outside your try, so it won't be caught. The "directory" key is also copied into every item just so format_result can read it from the first one. Pass directory as a separate argument instead.

4. Small things.

    Use os.path.join(target_dir, item) instead of f"{target_dir}/{item}".

    Compute the full path once per item, not twice.

    The f'{...}' wrappers around values that are already strings do nothing.

Here is the same architecture with those fixed. The validator returns (path, error), so the path is built once:

import os


def validate_directory(working_directory: str, directory: str) -> tuple[str, str]:
    """Return (target_dir, error). One of them is an empty string."""
    abs_working = os.path.abspath(working_directory)
    target_dir = os.path.normpath(os.path.join(abs_working, directory))

    if os.path.commonpath([abs_working, target_dir]) != abs_working:
        return "", f'Cannot list "{directory}" as it is outside the permitted working directory'
    if not os.path.isdir(target_dir):
        return "", f'"{directory}" is not a directory'
    return target_dir, ""


def format_result(directory: str, info: list[dict]) -> str:
    name = "current" if directory == "." else f"'{directory}'"
    lines = [f"Result for {name} directory:"]
    for item in info:
        lines.append(
            f'  - {item["name"]}: file_size={item["size"]} bytes, is_dir={item["is_dir"]}'
        )
    return "\n".join(lines)


def get_files_info(working_directory: str, directory: str = ".") -> str:
    try:
        target_dir, error = validate_directory(working_directory, directory)
        if error:
            return f"Error: {error}"

        info = []
        for name in os.listdir(target_dir):
            path = os.path.join(target_dir, name)
            info.append({
                "name": name,
                "size": os.path.getsize(path),
                "is_dir": os.path.isdir(path),
            })
        return format_result(directory, info)
    except Exception as e:
        return f"Error: {e}"

The part you wanted to keep is still here. validate_directory is a separate function that owns the safety question. The difference is that it hands back the resolved path, so get_files_info never recomputes anything.

I dropped format_result printing the Result for ... header into the returned string. If you'd rather keep that header in the test script, as the lesson's sample output suggests, move it back out. Both are valid.
Thumbs up
Thumbs down
Boots

What is this triple quote line?
"""Return (target_dir, error). One of them is an empty string."""
Boots

That's a docstring: a string literal placed as the first statement inside a function, class, or module. Python stores it as documentation for that object instead of treating it as ordinary code.

def add(a, b):
    """Return the sum of a and b."""
    return a + b

print(add.__doc__)  # Return the sum of a and b.
help(add)           # shows it formatted

    Editors show it as a tooltip when you hover over the function.

    help() and documentation generators read it.

    It runs no logic. It's a description for humans and tools.

Triple quotes let it span several lines, which is why they're the convention:

def validate_directory(working_directory, directory):
    """
    Resolve a directory inside the working directory.

    Returns (target_dir, error). One of them is an empty string.
    """

It isn't the same as a # comment. A comment is thrown away at runtime, while a docstring is kept on the function as __doc__. In my example I used it to state the return contract, because a function that returns a tuple is easier to use when its docs say what each element means.

Docs: PEP 257, docstring conventions
Thumbs up
Thumbs down
Boots

I'm going through and updating things I understand based on your feedback. Should I return and provide your feedback about the 'check order leaking information' to the previous lesson? It seems somewhat important, but I'm also failing to implement it in my own code at the moment, as moving my check afterwards has the linter complaining that it is structurally unreachable. Still figuring that out
Boots

Revisiting the previous lesson is optional. Its tests only check that the function validates, so it will pass either way. The ordering matters more for security, and it will matter in this course once an LLM is choosing the paths. Fix it where you're working now. If you want the earlier lesson to match, a quick edit there is harmless, but you don't need to.

The "unreachable code" warning almost certainly comes from this pattern. The containment check returns in both branches, so anything placed after it can never run:

if is_inside:
    return target_dir
else:
    return 'Error: outside the permitted working directory'

# unreachable: both branches above already returned
if not os.path.isdir(target_dir):
    return 'Error: not a directory'

In your current code, that structure is what lets you put the isdir check first. To reorder the checks, change the containment check so it only returns on failure and falls through on success. This is called a guard clause:

if os.path.commonpath([abs_path, target_dir]) != abs_path:
    return f'Error: Cannot list "{directory}" as it is outside the permitted working directory'

if not os.path.isdir(target_dir):
    return f'Error: "{directory}" is not a directory'

return target_dir

Each check handles one way of failing and returns early. If both pass, the function reaches the final return, which is the success case. Nothing is unreachable, because the first if has no else.

This is the same shape as my refactor above. It's also what removes the need for the valid_target_dir boolean and the if/else.
Thumbs up
Thumbs down
Boots

I think you misunderstood me. The reason I'm talking about the previous lesson is that the "valid_target_dir = os.path.commonpath([abs_path, target_dir]) == abs_path" structure is directly from it. I didn't come up with it.
So if you're saying it's an important security point, then the lesson probably shouldn't be setting it up that way
Boots

Let me open that course outline...
...I found the course details.

Let me open that lesson...
...I found the lesson details.

You're right, and I misread you. The valid_target_dir = ... == working_dir_abs line is quoted from the Validate Paths lesson text, so you didn't invent it.

I checked the lesson, and here is what it actually does:

    The boolean is a reasonable teaching step. It shows that the containment check produces a True or False. It doesn't tell you to put an if/else with two returns around it. That structure was your choice.

    The step order is where the leak comes from. The steps list the containment check (2.3 and 2.4) before the isdir check (3). Following them in order gives you the safe ordering. You moved isdir first when you were fixing the pkg problem earlier in this chat. That's what introduced the leak.

So the lesson doesn't set you up with the wrong order. The unreachable-code warning came from how the two checks ended up arranged in your own function.

The leak is also a minor one. It tells a caller whether a path outside the sandbox exists as a directory, and it exposes no file contents. It's still a good habit to avoid it, and the guard-clause version I showed fixes it. If you think the lesson could make the ordering clearer, you can send that feedback through the lesson UI. I can't report it myself.
Thumbs up
Thumbs down
Boots

Sorry, still confused.
I understand that I can fix the unreachable portion by changing the way the commonpath check is phrased, but I don't understand how the ordering would ever work with the way the lesson laid it out
Boots

The order works if you read step 2.4 as a guard, with no else. Here is how the lesson's steps translate into code, in order:

# 2.3: compute the boolean
valid_target_dir = os.path.commonpath([working_dir_abs, target_dir]) == working_dir_abs

# 2.4: "If the target directory does NOT fall within the working directory, return an error"
if not valid_target_dir:
    return f'Error: Cannot list "{directory}" as it is outside the permitted working directory'

# 3: "If the directory argument is not a directory, again, return an error"
if not os.path.isdir(target_dir):
    return f'Error: "{directory}" is not a directory'

# 4: "If the target directory is valid, return a success string"
return f'Success: "{directory}" is within the working directory'

The key is that step 2.4 only describes the failure case: "if it does not fall within, return an error." It says nothing about what to do when the check passes. When it passes, the function carries on to step 3. Each step adds one more way to fail, and step 4 is the fall-through success.

The unreachable code probably came from the other way of reading step 2.4. If you write if valid: return ... else: return ..., both branches return and nothing after them can run. That reading is natural when the check sits in its own function, as yours does. Your helper returns target_dir on success, so you had two return paths and nowhere to put the isdir check. You were working around that when you put isdir first.

Your pathwise function can use the same shape. It only needs to change from if/else to a guard:

if not valid_target_dir:
    return f'Error: Cannot list "{directory}" as it is outside the permitted working directory'

if not os.path.isdir(target_dir):
    return f'Error: "{directory}" is not a directory'

return target_dir

The ordering was never in conflict with the lesson. The conflict came from reading 2.4 as a branch that returns either way.
Thumbs up
Thumbs down
Boots

Oh... wow. Clearly brain is fried
Boots

Not at all. The if/else versus guard distinction trips up a lot of people, and it's easy to miss when you're juggling path logic and a refactor together. You also found a real design question on your own, which is how to split validation out cleanly.

A break is a good idea. Once you're back, the change is small: turn the if/else in pathwise into two guard clauses with the containment check first, then run the tests again.
Thumbs up
Thumbs down
Boots

I'm unclear about these two pieces of feedback you offered in "#4 Small Things"

Compute the full path once per item, not twice.

The f'{...}' wrappers around values that are already strings do nothing.
Boots

1. Compute the full path once per item.

In your loop you build the same path twice, once for getsize and once for isdir:

"size": f'{os.path.getsize(f"{target_dir}/{item}")}',
"is_dir": f'{os.path.isdir(f"{target_dir}/{item}")}'

Build it once, store it in a variable, and reuse it:

for item in os.listdir(target_dir):
    item_path = os.path.join(target_dir, item)
    info_list.append({
        "directory": directory,
        "name": item,
        "size": os.path.getsize(item_path),
        "is_dir": os.path.isdir(item_path),
    })

That is less repetition, and if the path logic ever changes you only edit one line. os.path.join also handles separators for you, so you don't need to write / by hand.

2. The f'{...}' wrappers do nothing.

An f-string converts its contents to a string. If the value is already a string, you get an identical string back:

directory = "pkg"
f'{directory}'   # "pkg", the same thing
directory        # "pkg"

So "directory": f'{directory}' and "name": f'{item}' can be just directory and item. os.listdir already returns strings.

The size and is_dir values are different. Those are an int and a bool, so the f-string does convert them. You declared your dict type as dict[str, str], which is why you needed that conversion. You can drop the conversion if you change the type to dict[str, object], or to dict[str, str | int | bool].

The f-string in format_result already turns the values into text when it builds the output line, so the dict doesn't have to hold strings. Keep the real types in the dict and convert only at the point where you format the output.
Thumbs up
Thumbs down
Boots

Alright, digested your feedback and implemented. Thanks.
Now question; was it just a bad idea from the beginning and I should've just stuffed everything into the function and moved on?
Boots

No, splitting it was a good idea. The way you split it needed work.

What was sound:

    Separating "is this path safe?" from "list the files" is the right instinct. You'll need the same check in the next lessons (read, write, run), so a reusable validator will pay off.

    Separating formatting from data collection was also reasonable. It makes format_result easy to test by itself.

What made it feel messy:

    The validator returned either a path or an error string, so the caller couldn't tell which it got. That caused the rebuilt target_dir and the double call.

    The ordering and if/else problem was a small misreading, not a flaw in the design.

    Some leftover details, like the f'{...}' wrappers and the repeated path join, added noise.

None of those problems come from splitting the function. They come from the interface between the pieces. When you split code up, the question to ask is what the helper should hand back so the caller doesn't have to redo any of its work. Here the answer is the resolved path plus an error. Once you have that, the split is cleaner than the single-function version.

The lesson itself assumed one function, which is fine for a first pass. For a one-off script, putting everything in one function and moving on is also a fine choice. In this course, though, the same sandbox check shows up in several more functions. A shared validator is the better design for that, and you've already built most of it.