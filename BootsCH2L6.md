Welp, let's get to it I guess.
So I eventually figured out that command is where we eventually want to stuff all of the arguments we're passing into subprocess.run(). I'm putting that off for now because I cannot get the thing to do anything useful.
I see that if I simply pass "python" into it, it seems to run python in some way shape or form as my terminal starts expecting commands of some sort and I have to ctrl-c out of it. But that seems to be as far as I can meaningfully get before every other thing I try produces one form of error or another.
Help me understand the subprocess.run() expectation, syntax, behavior, etc
Boots

Passing "python" did work: it launched Python without a script, so Python opened its interactive >>> prompt. subprocess.run() waits for the program to exit before continuing. You can type exit() to leave that prompt.

The key distinction: subprocess.run() takes the whole command as one list. The first item is the program to launch; each item after that is a separate argument to that program. By default, there’s no shell to split a string like "python --version" into two pieces.

Try this small experiment:

import subprocess

result = subprocess.run(["python", "--version"], capture_output=True, text=True)
print(result.returncode)
print(repr(result.stdout))
print(repr(result.stderr))

Here, --version tells Python to print its version and exit instead of opening a prompt. capture_output=True saves the program’s output in result.stdout and result.stderr rather than displaying it directly, and text=True makes those values strings instead of bytes. A returncode of 0 means the program reported success.

One useful debugging distinction: FileNotFoundError can mean run() couldn’t launch the executable, whereas a message in result.stderr with a nonzero exit code means the program launched but reported a problem.

What’s one exact subprocess.run(...) call that failed, and what error did it produce?
Thumbs up
Thumbs down
Boots

Jesus christ the Python documentation is awful. I don't understand how almost anything there is decipherable without a PhD in Python.
Anyway, you solved my initial hurdle, which was that args is apparently supposed to be a separate list from the other arguments being passed into subprocess.run(). The sort of thing useful documentation might mention early, or at all even.
I'm a little confused why we're passing "python" and not "uv run", but we'll deal with that later. Everything appears to be working, but now I'm at the next hurdle of not understanding how to pull the useful stuff out. It's passing back the CompletedProcess thing with the things we want like the stdout in there, but I can't figure out how to access it
Boots

The docs call stdout an attribute, which means you read it with a dot: result.stdout, not result.stdout().

Using the version-check example from before:

result = subprocess.run(["python", "--version"], capture_output=True, text=True)
print(repr(result.stdout))

result is the whole CompletedProcess object; result.stdout is just the captured standard output. repr() makes the difference between an empty string ('') and a newline ('\n') visible. If stdout wasn’t captured, result.stdout is None instead.

Using the same dot syntax, how would you inspect the captured error output and the exit code?
Thumbs up
Thumbs down
Boots

Can you explain why the test file seem to always put the tests into a function and then have this call I don't understand at the bottom, like:

if __name__ == "__main__":
    test()

Boots

That if block means “run the tests only when this file is the entry point, not when another file imports it.” It’s called the main guard.

Python sets __name__ automatically. For a file called test_run_python_file.py:

    Run it directly with uv run test_run_python_file.py: __name__ is "__main__", so test() runs.

    Import it with import test_run_python_file: __name__ is "test_run_python_file", so the test() call is skipped.

Putting the checks inside def test(): separates defining the tests from running them. An import still defines the function, so another file can call it explicitly. If you put the checks at the top level—or called test() at the bottom without the guard—they’d run on import too.

There’s nothing special about the name test here. The guard just controls when that particular function call happens.
Thumbs up
Thumbs down
Boots

I don't follow. I can vaguely understand that importing parses the text in the file, and since it's python code it executes, right?
But I don't get the name "main" thing. Like, I understand the intent you outlined, but does it not run at import because... it's missing the .py file extension during the import command?
And what is name or main? Where are they, why do they exist, where do they exist, what are they doing, etc
Boots

Yes: the first time you import a module, Python executes its top-level code. That includes evaluating the if statement. It’s the test() call inside it that gets skipped, not the file itself. The .py extension has nothing to do with that decision.

    __name__ is a variable Python automatically sets in each module’s global scope, before running its code. You can read it just like any other variable: print(__name__).

    "__main__" is a string. Python uses it as the __name__ value for the code that starts the program. For an imported module, Python instead sets __name__ to its import name.

Try putting this in demo.py:

print("Top-level code ran. __name__ is", __name__)

if __name__ == "__main__":
    print("The guarded code ran too.")

Run it directly with python demo.py:

Top-level code ran. __name__ is __main__
The guarded code ran too.

Now start a fresh Python session in the same directory and type import demo:

Top-level code ran. __name__ is demo

import demo takes a module name, not a filename. Python still finds and runs demo.py; it just sets __name__ differently. The guard itself is an ordinary string comparison: "demo" == "__main__" is false, so Python skips the indented line. In your test file, that line is test().
Thumbs up
Thumbs down
Boots

I guess I'll chalk this up to some weird coding black-magic and try not think about it. I'm not really understanding what you're telling me
Boots

Fair. I explained the naming rule before making clear what problem it solves.

Imagine checks.py ends with a bare test() call. Now another file does import checks just to borrow a function. Python reaches that bottom line during the import, and the tests run even though nobody asked for them. The guard prevents that surprise.

Here’s the closest thing to the “magic”: pretend Python writes one extra line at the top of checks.py before running it:
How Python got to checks.py	The line Python effectively adds
You ran python checks.py	__name__ = "__main__"
Another file did import checks	__name__ = "checks"

That line isn’t literally in the file; Python supplies the variable. Everything after that is regular Python: if __name__ == "__main__": compares two strings, and test() only runs if they match.

The bit worth keeping is: run this file to run the tests; import it to make the functions available without calling test().
Thumbs up
Thumbs down
Boots

Well so two follow-up questions.

    It sounds like you're telling my that python is injecting code during execution which we don't see; but presumably we can still have some control of this code it's injecting?

    So there's a hidden variable called name for every file we create with a .py extension, and the value for that variable changes depending on some rules of Python, one of which is if the file is being executed then name == "main", but if it's only being read then it's the filename without the extension?

Boots

You’re close. Two distinctions: Python sets a variable, rather than injecting code, and importing a file also executes its top-level code.

    Can you control __name__? The “extra line” was an analogy. Python sets __name__ before your code starts; it doesn’t insert a line into your file. You can read it with print(__name__) or even reassign it like any other variable. Reassigning it can change what the if sees, but it doesn’t change how Python started the file.

    When does it get which value? __name__ belongs to the module Python loads, not to the .py file sitting on disk. In a fresh Python process:
    How Python loads checks.py	Initial __name__	Does top-level code run?
    python checks.py	"__main__"	Yes
    import checks	"checks"	Yes

    "checks" is the import name, not a filename with .py chopped off. For example, import tools.checks would give the imported module the name "tools.checks".

So the guard doesn’t ask “Am I executing?” In both cases, it is. It asks “Am I the entry point for this program?”
Thumbs up
Thumbs down
Boots

I don't think I have anywhere near the understanding of computer science, programming languages, etc to properly understand what you're explaining, so I should probably just put this down. But I have to now ask at least one follow-up.
You said import tools.checks give the module a different name... but that only works if the code you're importing is in a folder inside your project labeled tools, and the filename of that code you're importing is checks.py, no? Meaning the module name, or import name (don't know which is more appropriate) is just the relative filepath to the thing you're importing, right?
So is that why you keep pushing back on 'it's not the filename with .py' chopped off? Because besides the clarification that it's actually the relative filepath with .py chopped off, I'm not seeing you giving me any compelling reason it's something more meaningful or profound than that
Boots

Yes—for ordinary .py files in your project, “drop .py and turn slashes into dots” is a good rule of thumb. I pushed back harder than I needed to.

The wrinkle is relative to where? import tools.checks doesn’t look for tools/checks.py relative to the file that wrote the import. Python looks for tools in its import search locations, then looks for checks inside tools. So tools could be in your project, but it could also be an installed package elsewhere.

For the main guard, the useful distinction is that Python can load the same file two ways:

    import tools.checks → __name__ is "tools.checks".

    python -m tools.checks → Python uses the same dotted name to find the file, but sets __name__ to "__main__" because you asked to run it as the entry point.

So your path intuition works for finding ordinary modules. It’s just not what determines __name__ when you run one as the entry point.
Thumbs up
Thumbs down
Boots

So in that example, 'tools' needs to be defined in the python environment variables? Or is that a bad analogy?
Boots

No, tools doesn’t need to be defined in an environment variable. Your analogy is close, though: Python has a list of places to look, not a list of package names you have to register.

Say main.py and tools/ are side by side in /my-project. When you run python main.py, Python normally puts /my-project on its import search list (sys.path). Then import tools.checks finds tools inside /my-project and checks.py inside tools.

There is an optional environment variable called PYTHONPATH that adds places to search. If you needed it here, you’d add /my-project, the directory containing tools, not tools itself.