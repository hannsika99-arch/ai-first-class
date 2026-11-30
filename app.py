import os
from dotenv import load_dotenv

load_dotenv()

if os.getenv("GROQ_API_KEY"):
    print("Groq key loaded!")
else:
    print("Groq key is missing.")


    print("Hello, GitHub!")
print("My name is Hannsika.")
print("I am learning Python and Git.")
print("This is my first GitHub project.")